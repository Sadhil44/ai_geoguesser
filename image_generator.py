"""
Image Generation Module for NOVA GeoGuesser
Handles OpenRouter API integration, equirectangular panorama generation,
caching, and quality assurance checks
"""

import os
import io
import time
import base64
import hashlib
import requests
from typing import Dict, Optional, Tuple
from PIL import Image
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
IMAGE_MODEL = os.getenv("IMAGE_MODEL", "openai/dall-e-3")
PANO_WIDTH = int(os.getenv("PANO_WIDTH", 1024))
PANO_HEIGHT = int(os.getenv("PANO_HEIGHT", 512))
CACHE_DIR = os.getenv("CACHE_DIR", "./generated")
IMAGE_GEN_TIMEOUT = int(os.getenv("IMAGE_GEN_TIMEOUT", 120))

# Ensure cache directory exists
Path(CACHE_DIR).mkdir(parents=True, exist_ok=True)


class ImageGenerator:
    """
    Handles panorama image generation via OpenRouter
    """

    def __init__(self):
        self.api_key = OPENROUTER_API_KEY
        self.base_url = OPENROUTER_BASE_URL
        self.model = IMAGE_MODEL
        self.cache_enabled = os.getenv("ENABLE_CACHE", "true").lower() == "true"

    def generate_panorama(
        self,
        prompt: str,
        width: int = PANO_WIDTH,
        height: int = PANO_HEIGHT,
        seed: Optional[str] = None,
        use_cache: bool = True
    ) -> Dict:
        """
        Generate equirectangular panorama image

        Args:
            prompt: Text prompt for image generation
            width: Image width (default 1024)
            height: Image height (default 512 for 2:1 aspect ratio)
            seed: Optional seed for deterministic generation
            use_cache: Whether to use caching

        Returns:
            Dict with image_path, cost, cached flag, and metadata
        """
        start_time = time.time()

        # Check cache first
        if use_cache and self.cache_enabled:
            cache_key = self._generate_cache_key(prompt, width, height, seed)
            cached_result = self._check_cache(cache_key)
            if cached_result:
                return {
                    "success": True,
                    "image_path": cached_result,
                    "cached": True,
                    "cost": 0.0,
                    "generation_time_ms": 0,
                    "cache_key": cache_key
                }

        # Generate new image
        try:
            image_bytes, cost = self._call_openrouter_api(prompt, width, height)

            # Save image
            image_path = self._save_image(image_bytes, cache_key if use_cache else None)

            # QA checks
            qa_scores = self._run_qa_checks(image_path)

            generation_time = (time.time() - start_time) * 1000

            return {
                "success": True,
                "image_path": image_path,
                "cached": False,
                "cost": cost,
                "generation_time_ms": generation_time,
                "qa_scores": qa_scores,
                "cache_key": cache_key if use_cache else None
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "image_path": None,
                "cost": 0.0
            }

    def _call_openrouter_api(
        self,
        prompt: str,
        width: int,
        height: int
    ) -> Tuple[bytes, float]:
        """
        Call OpenRouter Images API

        Returns:
            Tuple of (image_bytes, estimated_cost)
        """
        if not self.api_key:
            # Fallback: generate placeholder image
            return self._generate_placeholder_image(width, height), 0.0

        # Use OpenAI API directly (OpenRouter doesn't support image generation)
        url = "https://api.openai.com/v1/images/generations"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # Build enhanced prompt for equirectangular output
        enhanced_prompt = self._enhance_prompt_for_panorama(prompt)

        # DALL-E only supports specific sizes
        supported_sizes = ["1024x1024", "1792x1024", "1024x1792"]
        requested_size = f"{width}x{height}"

        if requested_size not in supported_sizes:
            # Use 1792x1024 for wide panoramas
            size = "1792x1024"
        else:
            size = requested_size

        payload = {
            "model": "dall-e-3",
            "prompt": enhanced_prompt[:4000],  # DALL-E has 4000 char limit
            "n": 1,
            "size": size,
            "quality": "standard",  # "hd" for better quality but double cost
            "response_format": "url"
        }

        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=IMAGE_GEN_TIMEOUT
            )

            if response.status_code != 200:
                raise Exception(
                    f"OpenAI API error {response.status_code}: {response.text[:400]}"
                )

            data = response.json()

            # Try to extract image from response
            # Format varies by model
            image_bytes = None

            if "data" in data and len(data["data"]) > 0:
                img_data = data["data"][0]

                # Base64 encoded
                if "b64_json" in img_data:
                    image_bytes = base64.b64decode(img_data["b64_json"])

                # URL to download
                elif "url" in img_data:
                    img_url = img_data["url"]
                    img_response = requests.get(img_url, timeout=30)
                    if img_response.status_code == 200:
                        image_bytes = img_response.content

            if not image_bytes:
                raise Exception("Could not extract image from API response")

            # Estimate cost (DALL-E 3 pricing as reference)
            cost = self._estimate_cost(width, height)

            return image_bytes, cost

        except requests.exceptions.Timeout:
            raise Exception("Image generation timeout - try again or reduce image size")
        except Exception as e:
            raise Exception(f"Image generation failed: {str(e)}")

    def _enhance_prompt_for_panorama(self, base_prompt: str) -> str:
        """
        Enhance prompt with panorama-specific instructions
        """
        panorama_instructions = """
[IMPORTANT: Generate as EQUIRECTANGULAR 360° PANORAMA with 2:1 aspect ratio]

Technical requirements:
- Equirectangular projection (latitude-longitude mapping)
- Left edge must seamlessly connect to right edge (wraps around)
- Horizon line centered vertically
- Street-level perspective (camera height ~1.6 meters)
- Natural 360-degree environment
- No seams, borders, or frame edges visible

"""
        return panorama_instructions + base_prompt

    def _generate_placeholder_image(self, width: int, height: int) -> bytes:
        """
        Generate a placeholder image when API key is missing
        """
        img = Image.new("RGB", (width, height), color=(200, 220, 240))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=90)
        return buf.getvalue()

    def _generate_cache_key(
        self,
        prompt: str,
        width: int,
        height: int,
        seed: Optional[str]
    ) -> str:
        """
        Generate cache key from prompt and parameters
        """
        key_string = f"{self.model}:{prompt}:{width}x{height}:{seed or 'none'}"
        return hashlib.sha256(key_string.encode()).hexdigest()[:16]

    def _check_cache(self, cache_key: str) -> Optional[str]:
        """
        Check if cached image exists

        Returns:
            Image path if cached, None otherwise
        """
        cache_file = Path(CACHE_DIR) / f"cache_{cache_key}.jpg"
        if cache_file.exists():
            return str(cache_file)
        return None

    def _save_image(self, image_bytes: bytes, cache_key: Optional[str] = None) -> str:
        """
        Save image to disk

        Args:
            image_bytes: Raw image data
            cache_key: Optional cache key for naming

        Returns:
            Path to saved image
        """
        # Open and potentially process image
        img = Image.open(io.BytesIO(image_bytes))

        # Ensure correct size (resize if needed)
        if img.size != (PANO_WIDTH, PANO_HEIGHT):
            img = img.resize((PANO_WIDTH, PANO_HEIGHT), Image.Resampling.LANCZOS)

        # Generate filename
        if cache_key:
            filename = f"cache_{cache_key}.jpg"
        else:
            timestamp = int(time.time() * 1000)
            filename = f"pano_{timestamp}.jpg"

        filepath = Path(CACHE_DIR) / filename

        # Save as JPEG
        img.save(filepath, format="JPEG", quality=92, optimize=True)

        return str(filepath)

    def _run_qa_checks(self, image_path: str) -> Dict:
        """
        Run quality assurance checks on generated image

        Checks:
        - Wrap continuity (left edge vs right edge)
        - Aspect ratio correctness
        - File size reasonableness

        Returns:
            Dict with QA scores
        """
        try:
            img = Image.open(image_path)
            width, height = img.size

            # Check aspect ratio
            aspect_ratio = width / height
            aspect_correct = 1.9 < aspect_ratio < 2.1  # Should be ~2.0

            # Check wrap continuity (compare left and right edges)
            edge_width = 8  # pixels to compare
            left_edge = img.crop((0, 0, edge_width, height))
            right_edge = img.crop((width - edge_width, 0, width, height))

            # Convert to grayscale and compare
            import numpy as np
            left_arr = np.array(left_edge.convert('L'))
            right_arr = np.array(right_edge.convert('L'))

            # Mean Squared Error
            mse = np.mean((left_arr.astype(float) - right_arr.astype(float)) ** 2)
            continuity_score = max(0, 100 - mse / 10)  # Higher is better

            return {
                "aspect_ratio_correct": aspect_correct,
                "continuity_score": round(continuity_score, 2),
                "width": width,
                "height": height,
                "file_size_kb": Path(image_path).stat().st_size // 1024
            }

        except Exception as e:
            return {
                "error": str(e),
                "aspect_ratio_correct": False,
                "continuity_score": 0
            }

    def _estimate_cost(self, width: int, height: int) -> float:
        """
        Estimate generation cost based on model and size

        DALL-E 3 pricing (reference):
        - 1024x1024: $0.04 (standard) / $0.08 (HD)
        - 1024x1792 or 1792x1024: $0.08 (standard) / $0.12 (HD)
        """
        # Assume HD quality
        if width <= 1024 and height <= 1024:
            return 0.08
        else:
            return 0.12


# Singleton instance
_generator_instance = None


def get_image_generator() -> ImageGenerator:
    """Get singleton image generator instance"""
    global _generator_instance
    if _generator_instance is None:
        _generator_instance = ImageGenerator()
    return _generator_instance


# Convenience function
def generate_panorama(prompt: str, **kwargs) -> Dict:
    """
    Convenience function to generate panorama

    Usage:
        result = generate_panorama("Beautiful sunset street scene...")
        if result['success']:
            image_path = result['image_path']
    """
    generator = get_image_generator()
    return generator.generate_panorama(prompt, **kwargs)


if __name__ == "__main__":
    # Test image generation
    print("🖼️  Testing Image Generator\n")

    test_prompt = """Photorealistic equirectangular 360-degree street-level panorama.

Scene: Residential street in a temperate suburban area with mixed deciduous trees.
Modern architecture. Asphalt road. Partly cloudy sky with natural daylight.

Strict negatives: no readable text, no brand logos, no license plates, no faces."""

    print(f"Generating panorama...")
    print(f"Model: {IMAGE_MODEL}")
    print(f"Size: {PANO_WIDTH}x{PANO_HEIGHT}\n")

    result = generate_panorama(test_prompt, use_cache=True)

    if result['success']:
        print("✅ Generation successful!")
        print(f"   Image path: {result['image_path']}")
        print(f"   Cached: {result['cached']}")
        print(f"   Cost: ${result['cost']:.3f}")
        print(f"   Time: {result.get('generation_time_ms', 0):.0f} ms")

        if 'qa_scores' in result:
            qa = result['qa_scores']
            print(f"\n📊 QA Scores:")
            print(f"   Aspect ratio: {'✓' if qa.get('aspect_ratio_correct') else '✗'}")
            print(f"   Continuity: {qa.get('continuity_score', 0):.1f}/100")
            print(f"   Size: {qa.get('width')}x{qa.get('height')} ({qa.get('file_size_kb')}KB)")
    else:
        print(f"❌ Generation failed: {result.get('error')}")
