"""
Agentic AI system for NOVA GeoGuesser
Implements Scene Planner, Synthesis Orchestrator, Fairness/Game Designer, and Judge/Scoring agents
"""

import os
import time
import json
import hashlib
import random
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from abc import ABC, abstractmethod


# ============================================
# Agent Base Classes
# ============================================

@dataclass
class AgentMessage:
    """Message passed between agents"""
    role: str  # 'system', 'user', 'agent', 'tool'
    content: str
    metadata: Optional[Dict] = None
    timestamp: Optional[float] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()


@dataclass
class ToolCall:
    """Represents a tool call made by an agent"""
    tool_name: str
    parameters: Dict
    result: Optional[Any] = None
    success: bool = True
    error: Optional[str] = None
    duration_ms: Optional[float] = None


@dataclass
class AgentState:
    """State maintained by an agent during execution"""
    agent_name: str
    messages: List[AgentMessage]
    tool_calls: List[ToolCall]
    retries: int = 0
    max_retries: int = 2
    status: str = "pending"  # pending, running, completed, failed
    metadata: Dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class Agent(ABC):
    """Base class for all agents"""

    def __init__(self, name: str, max_retries: int = 2):
        self.name = name
        self.max_retries = max_retries
        self.state = AgentState(
            agent_name=name,
            messages=[],
            tool_calls=[],
            max_retries=max_retries
        )

    @abstractmethod
    def execute(self, input_data: Dict) -> Dict:
        """Execute agent logic - must be implemented by subclasses"""
        pass

    def call_tool(self, tool_name: str, parameters: Dict) -> ToolCall:
        """Call a tool and record the result"""
        start_time = time.time()

        tool_call = ToolCall(
            tool_name=tool_name,
            parameters=parameters
        )

        try:
            # Get tool function
            tool_func = getattr(self, f"_tool_{tool_name}", None)
            if tool_func is None:
                raise ValueError(f"Unknown tool: {tool_name}")

            # Execute tool
            tool_call.result = tool_func(**parameters)
            tool_call.success = True

        except Exception as e:
            tool_call.success = False
            tool_call.error = str(e)
            tool_call.result = None

        tool_call.duration_ms = (time.time() - start_time) * 1000
        self.state.tool_calls.append(tool_call)

        return tool_call

    def log_message(self, role: str, content: str, metadata: Optional[Dict] = None):
        """Log a message to agent state"""
        msg = AgentMessage(role=role, content=content, metadata=metadata)
        self.state.messages.append(msg)

    def get_execution_log(self) -> Dict:
        """Get formatted execution log for debugging/judge mode"""
        return {
            "agent_name": self.name,
            "status": self.state.status,
            "retries": self.state.retries,
            "messages": [asdict(msg) for msg in self.state.messages],
            "tool_calls": [asdict(tc) for tc in self.state.tool_calls],
            "metadata": self.state.metadata
        }


# ============================================
# Scene Planner Agent
# ============================================

class ScenePlannerAgent(Agent):
    """
    Inputs: lat/lng coordinates
    Tools: osm_lookup, elevation_biome, weather_stub, signage_style_heuristic
    Output: Panorama Prompt Spec (biome, road class, density, sky, negatives)
    """

    def __init__(self):
        super().__init__(name="ScenePlanner")

    def execute(self, input_data: Dict) -> Dict:
        """Generate panorama prompt specification from location data"""
        self.state.status = "running"
        self.log_message("user", f"Planning scene for location: {input_data}")

        lat = input_data['lat']
        lng = input_data['lng']

        try:
            # Tool 1: OSM Lookup (road attributes)
            osm_data = self.call_tool("osm_lookup", {"lat": lat, "lng": lng})

            # Tool 2: Elevation & Biome estimation
            biome_data = self.call_tool("elevation_biome", {"lat": lat, "lng": lng})

            # Tool 3: Weather heuristic
            weather_data = self.call_tool("weather_stub", {"lat": lat, "lng": lng})

            # Tool 4: Signage style heuristic
            signage_data = self.call_tool("signage_style_heuristic", {"lat": lat, "lng": lng})

            # Synthesize prompt spec
            prompt_spec = self._build_prompt_spec(
                osm_data.result,
                biome_data.result,
                weather_data.result,
                signage_data.result
            )

            self.state.status = "completed"
            self.log_message("agent", f"Generated prompt spec: {prompt_spec}")

            return {
                "success": True,
                "prompt_spec": prompt_spec,
                "agent_logs": self.get_execution_log()
            }

        except Exception as e:
            self.state.status = "failed"
            self.log_message("system", f"Error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "agent_logs": self.get_execution_log()
            }

    def _build_prompt_spec(self, osm_data: Dict, biome_data: Dict,
                          weather_data: Dict, signage_data: Dict) -> Dict:
        """Build final prompt specification"""
        return {
            "biome": biome_data.get("biome", "temperate"),
            "vegetation": biome_data.get("vegetation", "mixed"),
            "road_class": osm_data.get("road_class", "residential"),
            "road_surface": osm_data.get("surface", "asphalt"),
            "lanes": osm_data.get("lanes", 2),
            "settlement_density": osm_data.get("density", "suburban"),
            "architecture_style": osm_data.get("architecture", "modern"),
            "sky_condition": weather_data.get("sky", "clear"),
            "lighting": weather_data.get("lighting", "natural daylight"),
            "signage_style": signage_data.get("style", "generic"),
            "side_of_road": osm_data.get("side_of_road", "right"),
            "negatives": [
                "readable text", "brand logos", "license plates",
                "faces", "flags", "country names", "city names"
            ]
        }

    # ============================================
    # Tools (MCP-compatible)
    # ============================================

    def _tool_osm_lookup(self, lat: float, lng: float) -> Dict:
        """
        Lookup OpenStreetMap attributes for location
        In production: call Overpass API or OSM geocoding
        MVP: heuristic-based estimation
        """
        # Heuristic: use lat/lng to estimate region characteristics
        region_data = self._estimate_region(lat, lng)

        return {
            "road_class": region_data.get("road_class", "residential"),
            "surface": "asphalt",
            "lanes": 2,
            "density": region_data.get("density", "suburban"),
            "architecture": region_data.get("architecture", "modern"),
            "side_of_road": "right" if lng > -20 else "right"  # Simplified
        }

    def _tool_elevation_biome(self, lat: float, lng: float) -> Dict:
        """
        Estimate biome and vegetation from lat/lng
        MVP: climate zone heuristics
        """
        # Climate zones based on latitude
        abs_lat = abs(lat)

        if abs_lat < 23.5:
            biome = "tropical"
            vegetation = "palm trees, tropical plants"
        elif abs_lat < 35:
            biome = "subtropical"
            vegetation = "mixed deciduous and evergreen"
        elif abs_lat < 50:
            biome = "temperate"
            vegetation = "deciduous trees, grass"
        elif abs_lat < 66.5:
            biome = "continental"
            vegetation = "coniferous forest, sparse"
        else:
            biome = "arctic"
            vegetation = "tundra, minimal"

        return {
            "biome": biome,
            "vegetation": vegetation,
            "elevation_est": "low"  # Simplified
        }

    def _tool_weather_stub(self, lat: float, lng: float) -> Dict:
        """
        Weather condition heuristic
        MVP: reasonable defaults
        """
        # Random variation for diversity
        conditions = ["clear", "partly cloudy", "overcast"]
        weights = [0.6, 0.3, 0.1]

        return {
            "sky": random.choices(conditions, weights=weights)[0],
            "lighting": "natural daylight",
            "time_of_day": "midday"
        }

    def _tool_signage_style_heuristic(self, lat: float, lng: float) -> Dict:
        """
        Estimate signage/infrastructure style
        MVP: region-based heuristics
        """
        region_data = self._estimate_region(lat, lng)

        return {
            "style": region_data.get("signage_style", "generic"),
            "units": region_data.get("units", "metric")
        }

    def _estimate_region(self, lat: float, lng: float) -> Dict:
        """Helper: estimate region characteristics from coordinates"""

        # North America
        if -125 <= lng <= -65 and 25 <= lat <= 50:
            return {
                "road_class": "residential",
                "density": "suburban",
                "architecture": "modern North American",
                "signage_style": "North American",
                "units": "imperial"
            }

        # Europe
        elif -10 <= lng <= 40 and 36 <= lat <= 71:
            return {
                "road_class": "urban",
                "density": "urban",
                "architecture": "European classic",
                "signage_style": "European",
                "units": "metric"
            }

        # East Asia
        elif 100 <= lng <= 145 and 20 <= lat <= 45:
            return {
                "road_class": "urban",
                "density": "dense urban",
                "architecture": "East Asian modern",
                "signage_style": "East Asian",
                "units": "metric"
            }

        # Australia
        elif 115 <= lng <= 155 and -40 <= lat <= -10:
            return {
                "road_class": "highway",
                "density": "rural",
                "architecture": "modern",
                "signage_style": "Commonwealth",
                "units": "metric"
            }

        # Default
        else:
            return {
                "road_class": "residential",
                "density": "suburban",
                "architecture": "modern",
                "signage_style": "generic",
                "units": "metric"
            }


# ============================================
# Synthesis Orchestrator Agent
# ============================================

class SynthesisOrchestratorAgent(Agent):
    """
    Tools: openrouter_image_gen, cache_lookup, safety_screener
    Output: 1024x512 equirectangular panorama
    """

    def __init__(self):
        super().__init__(name="SynthesisOrchestrator")

    def execute(self, input_data: Dict) -> Dict:
        """Generate panorama image from prompt spec"""
        self.state.status = "running"
        self.log_message("user", f"Synthesizing panorama with spec: {input_data}")

        prompt_spec = input_data.get('prompt_spec', {})
        enable_cache = input_data.get('enable_cache', True)

        try:
            # Build full prompt
            full_prompt = self._build_image_prompt(prompt_spec)

            # Tool 1: Cache lookup
            if enable_cache:
                cache_result = self.call_tool("cache_lookup", {
                    "prompt": full_prompt,
                    "model": os.getenv("IMAGE_MODEL", "openai/dall-e-3")
                })

                if cache_result.success and cache_result.result:
                    self.log_message("agent", "Cache hit! Using cached image")
                    self.state.status = "completed"
                    return {
                        "success": True,
                        "image_path": cache_result.result['image_path'],
                        "cached": True,
                        "cost": 0.0,
                        "agent_logs": self.get_execution_log()
                    }

            # Tool 2: Generate image (cache miss)
            gen_result = self.call_tool("openrouter_image_gen", {
                "prompt": full_prompt,
                "width": int(os.getenv("PANO_WIDTH", 1024)),
                "height": int(os.getenv("PANO_HEIGHT", 512))
            })

            if not gen_result.success:
                raise Exception(f"Image generation failed: {gen_result.error}")

            image_path = gen_result.result['image_path']
            cost = gen_result.result.get('cost', 0.08)

            # Tool 3: Safety screening
            safety_result = self.call_tool("safety_screener", {
                "image_path": image_path
            })

            self.state.status = "completed"
            self.log_message("agent", f"Panorama generated successfully: {image_path}")

            return {
                "success": True,
                "image_path": image_path,
                "cached": False,
                "cost": cost,
                "safety_score": safety_result.result if safety_result.success else {},
                "agent_logs": self.get_execution_log()
            }

        except Exception as e:
            self.state.status = "failed"
            self.log_message("system", f"Error: {str(e)}")

            # Retry logic
            if self.state.retries < self.max_retries:
                self.state.retries += 1
                self.log_message("system", f"Retrying... (attempt {self.state.retries + 1})")
                return self.execute(input_data)

            return {
                "success": False,
                "error": str(e),
                "agent_logs": self.get_execution_log()
            }

    def _build_image_prompt(self, spec: Dict) -> str:
        """Build detailed image generation prompt from spec"""
        # Extract spec components
        biome = spec.get("biome", "temperate")
        vegetation = spec.get("vegetation", "mixed")
        road_class = spec.get("road_class", "residential")
        road_surface = spec.get("road_surface", "asphalt")
        settlement = spec.get("settlement_density", "suburban")
        architecture = spec.get("architecture_style", "modern")
        sky = spec.get("sky_condition", "clear")
        lighting = spec.get("lighting", "natural daylight")

        # Build prompt
        prompt = f"""Photorealistic equirectangular 360-degree street-level panorama photograph, 2:1 aspect ratio, latitude-longitude projection with seamless left-right edges.

Scene: {road_class} street in a {settlement} {biome} area with {vegetation}. {architecture} architecture. {road_surface} road surface. {sky} sky with {lighting}.

Technical requirements:
- Equirectangular projection (sphere-mapped)
- Horizon centered horizontally
- Seamless wrap at edges (left edge = right edge)
- Street-level perspective (1.6m height)
- Wide field of view
- Natural photorealistic quality
- No visible seams or distortion artifacts

Strict negatives (must avoid):
- Readable text of any kind
- Brand logos or trademarks
- License plates
- Recognizable faces
- Country flags
- City or country names
- Signs with legible words

Style: Photographic realism, natural lighting, authentic street photography aesthetic."""

        return prompt

    # ============================================
    # Tools (Placeholder - will implement full versions)
    # ============================================

    def _tool_cache_lookup(self, prompt: str, model: str) -> Optional[Dict]:
        """Look up cached image"""
        # Will implement with database integration
        return None

    def _tool_openrouter_image_gen(self, prompt: str, width: int, height: int) -> Dict:
        """Generate image via OpenRouter - placeholder"""
        # Will be implemented in image_generator.py module
        # For now, return placeholder
        return {
            "image_path": "./generated/placeholder.png",
            "cost": 0.08
        }

    def _tool_safety_screener(self, image_path: str) -> Dict:
        """Screen image for safety/fairness - placeholder"""
        # Future: OCR detection, face detection, NSFW filter
        return {
            "ocr_score": 0.0,
            "nsfw_score": 0.0,
            "face_score": 0.0,
            "passed": True
        }


# ============================================
# Fairness & Game Designer Agent
# ============================================

class FairnessGameDesignerAgent(Agent):
    """
    Tools: hint_governor, difficulty_tuner
    Output: Player panorama + difficulty tags
    """

    def __init__(self):
        super().__init__(name="FairnessGameDesigner")

    def execute(self, input_data: Dict) -> Dict:
        """Apply fairness rules and difficulty tuning"""
        self.state.status = "running"

        try:
            image_path = input_data['image_path']
            prompt_spec = input_data.get('prompt_spec', {})
            difficulty = input_data.get('difficulty', 'medium')

            # Tool 1: Difficulty tuner
            difficulty_result = self.call_tool("difficulty_tuner", {
                "spec": prompt_spec,
                "target_difficulty": difficulty
            })

            # Tool 2: Hint governor
            hint_result = self.call_tool("hint_governor", {
                "spec": prompt_spec,
                "difficulty": difficulty
            })

            self.state.status = "completed"

            return {
                "success": True,
                "image_path": image_path,
                "difficulty_tags": difficulty_result.result,
                "hints": hint_result.result,
                "agent_logs": self.get_execution_log()
            }

        except Exception as e:
            self.state.status = "failed"
            return {
                "success": False,
                "error": str(e),
                "agent_logs": self.get_execution_log()
            }

    def _tool_difficulty_tuner(self, spec: Dict, target_difficulty: str) -> Dict:
        """Tune difficulty tags"""
        return {
            "difficulty": target_difficulty,
            "cue_density": "normal",
            "signage_blur": 0.0
        }

    def _tool_hint_governor(self, spec: Dict, difficulty: str) -> Dict:
        """Generate appropriate hints"""
        hints = {
            "biome_hint": spec.get("biome", "unknown"),
            "hemisphere_hint": "available",
            "road_type_hint": "available" if difficulty == "easy" else "hidden"
        }
        return hints


# ============================================
# Judge & Scoring Agent
# ============================================

class JudgeScoringAgent(Agent):
    """
    Tools: haversine, streak_manager, cheat_guard
    Output: Points, feedback
    """

    def __init__(self):
        super().__init__(name="JudgeScoring")

    def execute(self, input_data: Dict) -> Dict:
        """Score a guess"""
        self.state.status = "running"

        try:
            actual_lat = input_data['actual_lat']
            actual_lng = input_data['actual_lng']
            guess_lat = input_data['guess_lat']
            guess_lng = input_data['guess_lng']
            previous_distance = input_data.get('previous_distance')

            # Tool 1: Calculate distance
            distance_result = self.call_tool("haversine", {
                "lat1": actual_lat, "lng1": actual_lng,
                "lat2": guess_lat, "lng2": guess_lng
            })

            distance_km = distance_result.result

            # Tool 2: Calculate base points
            points = self._calculate_points(distance_km)

            # Tool 3: Streak management
            streak_result = self.call_tool("streak_manager", {
                "distance_km": distance_km,
                "previous_distance": previous_distance
            })

            streak_bonus = streak_result.result.get("bonus_multiplier", 1.0)
            final_points = int(points * streak_bonus)

            # Tool 4: Cheat guard (basic validation)
            cheat_result = self.call_tool("cheat_guard", {
                "distance_km": distance_km,
                "time_taken": input_data.get("time_taken", 30)
            })

            self.state.status = "completed"

            return {
                "success": True,
                "distance_km": distance_km,
                "points": final_points,
                "base_points": points,
                "streak_bonus": streak_bonus - 1.0,
                "cheat_check": cheat_result.result,
                "agent_logs": self.get_execution_log()
            }

        except Exception as e:
            self.state.status = "failed"
            return {
                "success": False,
                "error": str(e),
                "agent_logs": self.get_execution_log()
            }

    def _calculate_points(self, distance_km: float) -> int:
        """Calculate base points from distance"""
        import math
        max_points = int(os.getenv("MAX_POINTS_PER_ROUND", 5000))
        decay = float(os.getenv("DISTANCE_DECAY", 700))

        points = max_points * math.exp(-distance_km / decay)
        return max(0, int(points))

    def _tool_haversine(self, lat1: float, lng1: float,
                       lat2: float, lng2: float) -> float:
        """Calculate haversine distance"""
        import math

        R = 6371.0  # Earth radius in km
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lng2 - lng1)

        a = math.sin(dphi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        return R * c

    def _tool_streak_manager(self, distance_km: float,
                            previous_distance: Optional[float]) -> Dict:
        """Manage streak bonuses"""
        bonus = 1.0

        if previous_distance is not None:
            # Streak bonus if both guesses are good (< 200km)
            if distance_km < 200 and previous_distance < 200:
                bonus = 1.1  # 10% bonus

        streak_cap = float(os.getenv("STREAK_BONUS_CAP", 1.5))
        bonus = min(bonus, streak_cap)

        return {
            "bonus_multiplier": bonus,
            "streak_active": bonus > 1.0
        }

    def _tool_cheat_guard(self, distance_km: float, time_taken: int) -> Dict:
        """Basic cheat detection"""
        # Flag suspicious patterns
        suspicious = False

        # Too perfect too fast
        if distance_km < 1 and time_taken < 5:
            suspicious = True

        return {
            "passed": not suspicious,
            "flags": ["suspiciously_fast"] if suspicious else []
        }


# ============================================
# Factory
# ============================================

def create_agent(agent_type: str) -> Agent:
    """Factory function to create agents"""
    agents = {
        "scene_planner": ScenePlannerAgent,
        "synthesis_orchestrator": SynthesisOrchestratorAgent,
        "fairness_game_designer": FairnessGameDesignerAgent,
        "judge_scoring": JudgeScoringAgent
    }

    agent_class = agents.get(agent_type)
    if agent_class is None:
        raise ValueError(f"Unknown agent type: {agent_type}")

    return agent_class()


if __name__ == "__main__":
    # Test agents
    print("🤖 Testing Agent System\n")

    # Test Scene Planner
    print("1. Testing Scene Planner Agent...")
    planner = create_agent("scene_planner")
    result = planner.execute({"lat": 40.7128, "lng": -74.0060})  # NYC
    print(f"   Result: {result['success']}")
    print(f"   Prompt Spec: {result.get('prompt_spec', {}).get('biome')}")

    # Test Judge/Scoring
    print("\n2. Testing Judge/Scoring Agent...")
    judge = create_agent("judge_scoring")
    result = judge.execute({
        "actual_lat": 40.7128,
        "actual_lng": -74.0060,
        "guess_lat": 40.7580,
        "guess_lng": -73.9855,
        "previous_distance": None
    })
    print(f"   Result: {result['success']}")
    print(f"   Distance: {result.get('distance_km', 0):.2f} km")
    print(f"   Points: {result.get('points', 0)}")

    print("\n✅ Agent system tests completed!")
