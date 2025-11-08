import base64
from textwrap import dedent

import streamlit as st
import streamlit.components.v1 as components


def render_panorama(image_b64: str, initial_yaw: float = 0.0, initial_pitch: float = 0.0,
                    fov: float = 75.0, quality_tag: str = "direct"):
    # Build a minimal three.js viewer via CDN
    html = f"""
    <div id=app style="width:100%;height:70vh;background:#000"></div>
    <script src="https://unpkg.com/three@0.156.1/build/three.min.js"></script>
    <script src="https://unpkg.com/three@0.156.1/examples/js/controls/OrbitControls.js"></script>
    <script>
    const container = document.getElementById('app');
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera({fov}, container.clientWidth/container.clientHeight, 0.1, 1100);
    const renderer = new THREE.WebGLRenderer({{antialias:true}});
    renderer.setSize(container.clientWidth, container.clientHeight);
    container.appendChild(renderer.domElement);

    const geometry = new THREE.SphereGeometry(500, 64, 32);
    geometry.scale(-1, 1, 1); // inside-out

    const img = 'data:image/jpeg;base64,{image_b64}';
    const loader = new THREE.TextureLoader();
    loader.load(img, (texture)=>{{
        const material = new THREE.MeshBasicMaterial({{ map: texture, toneMapped: false, side: THREE.BackSide }});
        const mesh = new THREE.Mesh(geometry, material);
        scene.add(mesh);
        animate();
    }});

    camera.position.set(0,0,0.1);
    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableZoom = true;
    controls.minDistance = 0.5; controls.maxDistance = 1.5; // not used much for pano
    controls.enablePan = false;
    controls.minPolarAngle = THREE.MathUtils.degToRad(5);
    controls.maxPolarAngle = THREE.MathUtils.degToRad(175);
    controls.rotateSpeed = 0.25;
    camera.fov = Math.min(85, Math.max(50, {fov}));
    camera.updateProjectionMatrix();

    // place seam behind initial view at yaw=180°
    controls.rotateLeft(Math.PI);
    controls.rotateUp(THREE.MathUtils.degToRad(-{initial_pitch}));
    controls.rotateLeft(THREE.MathUtils.degToRad({initial_yaw}));

    window.addEventListener('resize', ()=>{{
        camera.aspect = container.clientWidth/container.clientHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(container.clientWidth, container.clientHeight);
    }});

    function animate(){{
        requestAnimationFrame(animate);
        controls.update();
        renderer.render(scene, camera);
    }}
    </script>
    <div style="color:#9aa;padding-top:6px;font:12px/1.2 system-ui">quality: {quality_tag}</div>
    """
    components.html(dedent(html), height=520)

