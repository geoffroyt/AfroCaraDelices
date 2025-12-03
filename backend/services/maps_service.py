import os
import googlemaps
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class MapsService:
    def __init__(self):
        self.api_key = os.environ.get("GOOGLE_MAPS_API_KEY", "")
        self.gmaps = None
        
        if self.api_key:
            self.gmaps = googlemaps.Client(key=self.api_key)
    
    async def get_distance_and_duration(self, origin: str, destination: str) -> Optional[Dict]:
        """Get distance and duration between two addresses"""
        if not self.gmaps:
            logger.warning("Google Maps not configured")
            return None
        
        try:
            result = self.gmaps.distance_matrix(
                origins=[origin],
                destinations=[destination],
                mode="driving"
            )
            
            if result["rows"][0]["elements"][0]["status"] == "OK":
                element = result["rows"][0]["elements"][0]
                return {
                    "distance_km": element["distance"]["value"] / 1000,  # Convert to km
                    "distance_text": element["distance"]["text"],
                    "duration_minutes": element["duration"]["value"] / 60,  # Convert to minutes
                    "duration_text": element["duration"]["text"]
                }
        except Exception as e:
            logger.error(f"Failed to get distance: {str(e)}")
        
        return None
    
    async def geocode_address(self, address: str) -> Optional[Tuple[float, float]]:
        """Convert an address to latitude and longitude"""
        if not self.gmaps:
            logger.warning("Google Maps not configured")
            return None
        
        try:
            result = self.gmaps.geocode(address)
            if result:
                location = result[0]["geometry"]["location"]
                return (location["lat"], location["lng"])
        except Exception as e:
            logger.error(f"Failed to geocode address: {str(e)}")
        
        return None
    
    async def optimize_route(self, origin: str, waypoints: List[str], destination: str) -> Optional[Dict]:
        """Optimize delivery route with multiple stops"""
        if not self.gmaps:
            logger.warning("Google Maps not configured")
            return None
        
        try:
            result = self.gmaps.directions(
                origin=origin,
                destination=destination,
                waypoints=waypoints,
                optimize_waypoints=True,
                mode="driving"
            )
            
            if result:
                route = result[0]
                return {
                    "waypoint_order": route.get("waypoint_order", []),
                    "total_distance_km": sum(leg["distance"]["value"] for leg in route["legs"]) / 1000,
                    "total_duration_minutes": sum(leg["duration"]["value"] for leg in route["legs"]) / 60,
                    "overview_polyline": route["overview_polyline"]["points"]
                }
        except Exception as e:
            logger.error(f"Failed to optimize route: {str(e)}")
        
        return None
