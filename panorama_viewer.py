"""
360° Panorama Viewer Component for Streamlit
Uses three.js for true equirectangular panorama display
"""

import base64
from pathlib import Path
from typing import Optional


def create_panorama_viewer_html(
    image_path: str,
    initial_yaw: float = 0,
    initial_pitch: float = 0,
    initial_fov: float = 75,
    enable_controls: bool = True,
    show_compass: bool = True,
    judge_mode: bool = False
) -> str:
    """
    Create HTML/JS for three.js panorama viewer

    Args:
        image_path: Path to equirectangular panorama image
        initial_yaw: Initial horizontal rotation (degrees, 0-360)
        initial_pitch: Initial vertical rotation (degrees, -90 to 90)
        initial_fov: Initial field of view (degrees, 50-120)
        enable_controls: Allow user interaction
        show_compass: Show compass overlay
        judge_mode: Enable debug overlays (seam line, stats)

    Returns:
        HTML string with embedded viewer
    """

    # Convert image to base64 data URI
    image_data_uri = _image_to_data_uri(image_path)

    html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{
            margin: 0;
            padding: 0;
            overflow: hidden;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }}
        #panorama-container {{
            width: 100%;
            height: 100vh;
            position: relative;
            background: #000;
        }}
        #loading {{
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            color: white;
            font-size: 18px;
            text-align: center;
            z-index: 100;
        }}
        .spinner {{
            border: 4px solid rgba(255,255,255,0.3);
            border-top: 4px solid white;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 16px auto;
        }}
        @keyframes spin {{
            0% {{ transform: rotate(0deg); }}
            100% {{ transform: rotate(360deg); }}
        }}
        #compass {{
            position: absolute;
            top: 20px;
            right: 20px;
            background: rgba(0, 0, 0, 0.6);
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 14px;
            font-weight: 600;
            z-index: 10;
            backdrop-filter: blur(10px);
            display: {'block' if show_compass else 'none'};
        }}
        #debug-overlay {{
            position: absolute;
            bottom: 20px;
            left: 20px;
            background: rgba(0, 0, 0, 0.8);
            color: white;
            padding: 12px;
            border-radius: 8px;
            font-size: 12px;
            font-family: monospace;
            z-index: 10;
            display: {'block' if judge_mode else 'none'};
        }}
        #controls-hint {{
            position: absolute;
            bottom: 20px;
            right: 20px;
            background: rgba(255, 255, 255, 0.9);
            padding: 8px 12px;
            border-radius: 6px;
            font-size: 12px;
            z-index: 10;
            animation: fadeIn 0.5s ease-in;
        }}
        @keyframes fadeIn {{
            from {{ opacity: 0; }}
            to {{ opacity: 1; }}
        }}
    </style>
</head>
<body>
    <div id="panorama-container">
        <div id="loading">
            <div class="spinner"></div>
            <div>Loading panorama...</div>
        </div>
        <div id="compass">N 0°</div>
        <div id="debug-overlay">
            <div>Yaw: <span id="debug-yaw">0</span>°</div>
            <div>Pitch: <span id="debug-pitch">0</span>°</div>
            <div>FOV: <span id="debug-fov">75</span>°</div>
            <div>FPS: <span id="debug-fps">60</span></div>
        </div>
        <div id="controls-hint">
            🖱️ Drag to look around • Scroll to zoom
        </div>
    </div>

    <!-- Three.js from CDN -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>

    <script>
        // Configuration
        const CONFIG = {{
            initialYaw: {initial_yaw},
            initialPitch: {initial_pitch},
            initialFov: {initial_fov},
            enableControls: {str(enable_controls).lower()},
            showCompass: {str(show_compass).lower()},
            judgeMode: {str(judge_mode).lower()},
            imageDataUri: "{image_data_uri}"
        }};

        // Scene, camera, renderer
        let scene, camera, renderer;
        let sphere, texture;
        let isUserInteracting = false;
        let onPointerDownMouseX = 0, onPointerDownMouseY = 0;
        let lon = CONFIG.initialYaw, onPointerDownLon = 0;
        let lat = CONFIG.initialPitch, onPointerDownLat = 0;
        let phi = 0, theta = 0;
        let fov = CONFIG.initialFov;

        // FPS counter
        let frameCount = 0;
        let lastTime = performance.now();

        function init() {{
            const container = document.getElementById('panorama-container');

            // Create scene
            scene = new THREE.Scene();

            // Create camera
            camera = new THREE.PerspectiveCamera(
                fov,
                window.innerWidth / window.innerHeight,
                0.1,
                1100
            );
            camera.position.set(0, 0, 0);

            // Create sphere geometry (inside-out for panorama)
            const geometry = new THREE.SphereGeometry(500, 64, 32);
            geometry.scale(-1, 1, 1); // Invert for inside view

            // Load texture
            const loader = new THREE.TextureLoader();
            texture = loader.load(
                CONFIG.imageDataUri,
                function(texture) {{
                    // On load success
                    document.getElementById('loading').style.display = 'none';
                    setTimeout(() => {{
                        const hint = document.getElementById('controls-hint');
                        if (hint) hint.style.opacity = '0';
                        setTimeout(() => {{ if (hint) hint.style.display = 'none'; }}, 500);
                    }}, 3000);
                }},
                undefined,
                function(error) {{
                    console.error('Error loading panorama:', error);
                    document.getElementById('loading').innerHTML =
                        '<div style="color: #ff6b6b;">⚠️ Failed to load panorama</div>';
                }}
            );

            const material = new THREE.MeshBasicMaterial({{
                map: texture,
                side: THREE.BackSide
            }});

            sphere = new THREE.Mesh(geometry, material);
            scene.add(sphere);

            // Create renderer
            renderer = new THREE.WebGLRenderer({{ antialias: true }});
            renderer.setPixelRatio(window.devicePixelRatio);
            renderer.setSize(window.innerWidth, window.innerHeight);
            container.appendChild(renderer.domElement);

            // Event listeners
            if (CONFIG.enableControls) {{
                container.addEventListener('pointerdown', onPointerDown);
                container.addEventListener('pointermove', onPointerMove);
                container.addEventListener('pointerup', onPointerUp);
                container.addEventListener('wheel', onWheel);
            }}

            window.addEventListener('resize', onWindowResize);

            // Hide controls hint after interaction
            setTimeout(() => {{
                const hint = document.getElementById('controls-hint');
                if (hint) {{
                    hint.style.transition = 'opacity 0.5s';
                }}
            }}, 100);

            animate();
        }}

        function onPointerDown(event) {{
            isUserInteracting = true;
            onPointerDownMouseX = event.clientX;
            onPointerDownMouseY = event.clientY;
            onPointerDownLon = lon;
            onPointerDownLat = lat;
        }}

        function onPointerMove(event) {{
            if (!isUserInteracting) return;

            lon = (onPointerDownMouseX - event.clientX) * 0.1 + onPointerDownLon;
            lat = (event.clientY - onPointerDownMouseY) * 0.1 + onPointerDownLat;

            // Clamp pitch
            lat = Math.max(-85, Math.min(85, lat));
        }}

        function onPointerUp() {{
            isUserInteracting = false;
        }}

        function onWheel(event) {{
            event.preventDefault();
            fov += event.deltaY * 0.05;
            fov = Math.max(50, Math.min(90, fov)); // Clamp FOV
            camera.fov = fov;
            camera.updateProjectionMatrix();
        }}

        function onWindowResize() {{
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        }}

        function animate() {{
            requestAnimationFrame(animate);

            // Update camera orientation
            lat = Math.max(-85, Math.min(85, lat));
            phi = THREE.MathUtils.degToRad(90 - lat);
            theta = THREE.MathUtils.degToRad(lon);

            camera.position.x = 0.1 * Math.sin(phi) * Math.cos(theta);
            camera.position.y = 0.1 * Math.cos(phi);
            camera.position.z = 0.1 * Math.sin(phi) * Math.sin(theta);

            camera.lookAt(
                100 * Math.sin(phi) * Math.cos(theta),
                100 * Math.cos(phi),
                100 * Math.sin(phi) * Math.sin(theta)
            );

            renderer.render(scene, camera);

            // Update compass
            if (CONFIG.showCompass) {{
                updateCompass();
            }}

            // Update debug overlay
            if (CONFIG.judgeMode) {{
                updateDebugOverlay();
            }}

            // FPS counter
            frameCount++;
        }}

        function updateCompass() {{
            const compassEl = document.getElementById('compass');
            if (!compassEl) return;

            // Normalize yaw to 0-360
            let normalizedYaw = ((lon % 360) + 360) % 360;

            // Determine cardinal direction
            let direction = '';
            if (normalizedYaw < 22.5 || normalizedYaw >= 337.5) direction = 'N';
            else if (normalizedYaw < 67.5) direction = 'NE';
            else if (normalizedYaw < 112.5) direction = 'E';
            else if (normalizedYaw < 157.5) direction = 'SE';
            else if (normalizedYaw < 202.5) direction = 'S';
            else if (normalizedYaw < 247.5) direction = 'SW';
            else if (normalizedYaw < 292.5) direction = 'W';
            else direction = 'NW';

            compassEl.textContent = `${{direction}} ${{Math.round(normalizedYaw)}}°`;
        }}

        function updateDebugOverlay() {{
            const now = performance.now();
            if (now - lastTime >= 500) {{ // Update every 500ms
                const fps = Math.round(frameCount / ((now - lastTime) / 1000));
                document.getElementById('debug-fps').textContent = fps;
                frameCount = 0;
                lastTime = now;
            }}

            document.getElementById('debug-yaw').textContent = Math.round(lon);
            document.getElementById('debug-pitch').textContent = Math.round(lat);
            document.getElementById('debug-fov').textContent = Math.round(fov);
        }}

        // Initialize on page load
        window.addEventListener('DOMContentLoaded', init);
    </script>
</body>
</html>
"""

    return html_template


def _image_to_data_uri(image_path: str) -> str:
    """
    Convert image file to base64 data URI

    Args:
        image_path: Path to image file

    Returns:
        Data URI string (data:image/jpeg;base64,...)
    """
    try:
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        # Read image bytes
        with open(path, 'rb') as f:
            image_bytes = f.read()

        # Encode to base64
        b64_encoded = base64.b64encode(image_bytes).decode('utf-8')

        # Determine MIME type from extension
        mime_type = "image/jpeg"
        if path.suffix.lower() in ['.png']:
            mime_type = "image/png"
        elif path.suffix.lower() in ['.webp']:
            mime_type = "image/webp"

        return f"data:{mime_type};base64,{b64_encoded}"

    except Exception as e:
        print(f"Error creating data URI: {e}")
        # Return a placeholder 1x1 pixel
        return "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="


# Streamlit integration helper
def display_panorama_viewer(
    image_path: str,
    height: int = 600,
    **kwargs
) -> None:
    """
    Display panorama viewer in Streamlit

    Args:
        image_path: Path to panorama image
        height: Viewer height in pixels
        **kwargs: Additional arguments for create_panorama_viewer_html()

    Usage:
        import streamlit as st
        from panorama_viewer import display_panorama_viewer

        display_panorama_viewer("path/to/panorama.jpg", height=600)
    """
    import streamlit.components.v1 as components

    html_content = create_panorama_viewer_html(image_path, **kwargs)

    components.html(
        html_content,
        height=height,
        scrolling=False
    )


if __name__ == "__main__":
    # Test viewer HTML generation
    print("🌐 Testing Panorama Viewer Component\n")

    # Create a test HTML file
    test_html = create_panorama_viewer_html(
        image_path="./generated/test_pano.jpg",
        initial_yaw=120,
        initial_pitch=0,
        show_compass=True,
        judge_mode=True
    )

    output_path = Path("./test_panorama_viewer.html")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(test_html)

    print(f"✅ Test viewer HTML generated: {output_path}")
    print(f"   Open this file in a browser to test the 360° viewer")
    print(f"\n   Features:")
    print(f"   • Drag to rotate view")
    print(f"   • Scroll to zoom in/out")
    print(f"   • Compass showing current direction")
    print(f"   • Debug overlay with yaw/pitch/FOV/FPS")
