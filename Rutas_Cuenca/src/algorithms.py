"""
Implementación de algoritmos de búsqueda:
- A* (búsqueda informada con heurística)
- BFS (búsqueda en amplitud)
- DFS (búsqueda en profundidad)
"""
import math
import heapq
from typing import Dict, List, Tuple, Optional
from collections import deque


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calcula la distancia Haversine entre dos puntos geográficos.
    
    Args:
        lat1, lon1: Coordenadas del primer punto
        lat2, lon2: Coordenadas del segundo punto
    
    Returns:
        Distancia en kilómetros
    """
    R = 6371.0  # Radio de la Tierra en km
    lat1_rad, lat2_rad = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    
    a = (math.sin(dlat / 2) ** 2 + 
         math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2)
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c


def euclidean_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calcula una aproximación de distancia euclidiana en km.
    Aproximación: 1 grado ≈ 111 km
    
    Args:
        lat1, lon1: Coordenadas del primer punto
        lat2, lon2: Coordenadas del segundo punto
    
    Returns:
        Distancia aproximada en kilómetros
    """
    return math.sqrt((lat2 - lat1) ** 2 + (lon2 - lon1) ** 2) * 111.0


class AStarPathFinder:
    """
    Implementación del algoritmo A* para encontrar la ruta más corta.
    Utiliza distancia Haversine como función de costo y heurística.
    """
    
    def __init__(self, nodes: Dict, edges: Dict):
        """
        Inicializa el buscador de rutas.
        
        Args:
            nodes: Diccionario de nodos con coordenadas
            edges: Diccionario de conexiones entre nodos
        """
        self.nodes = nodes
        self.edges = edges
        self.explored: List[str] = []
        self.frontier: List[Tuple[float, int, str, List[str], float]] = []
    
    def heuristic(self, node: str, goal: str) -> float:
        """
        Función heurística: distancia euclidiana desde el nodo actual hasta el objetivo.
        
        Args:
            node: Nodo actual
            goal: Nodo objetivo
        
        Returns:
            Estimación de distancia al objetivo
        """
        n, g = self.nodes[node], self.nodes[goal]
        return euclidean_distance(n["lat"], n["lon"], g["lat"], g["lon"])
    
    def get_distance(self, node1: str, node2: str) -> float:
        """
        Calcula la distancia real entre dos nodos usando Haversine.
        
        Args:
            node1: Primer nodo
            node2: Segundo nodo
        
        Returns:
            Distancia en kilómetros
        """
        n1, n2 = self.nodes[node1], self.nodes[node2]
        return haversine_distance(n1["lat"], n1["lon"], n2["lat"], n2["lon"])
    
    def find_path(self, start: str, goal: str) -> Tuple[Optional[List[str]], float, int]:
        """
        Encuentra la ruta más corta usando el algoritmo A*.
        
        Args:
            start: Nodo de inicio
            goal: Nodo objetivo
        
        Returns:
            Tupla con (ruta, costo_total, nodos_explorados)
        """
        self.explored = []
        self.frontier = []
        counter = 0
        
        # Inicializar la frontera con el nodo inicial
        # Tupla: (f_score, counter, nodo_actual, ruta, g_score)
        heapq.heappush(self.frontier, (0.0, counter, start, [start], 0.0))
        visited = set()
        
        while self.frontier:
            f_score, _, current, path, g_score = heapq.heappop(self.frontier)
            
            if current in visited:
                continue
            
            visited.add(current)
            self.explored.append(current)
            
            # Si llegamos al objetivo, retornar la ruta
            if current == goal:
                return path, g_score, len(self.explored)
            
            # Explorar vecinos
            for neighbor in self.edges.get(current, []):
                if neighbor in visited:
                    continue
                
                # Calcular costos
                edge_cost = self.get_distance(current, neighbor)
                new_g = g_score + edge_cost  # Costo acumulado
                h = self.heuristic(neighbor, goal)  # Heurística
                f = new_g + h  # Función de evaluación f(n) = g(n) + h(n)
                
                counter += 1
                heapq.heappush(
                    self.frontier, 
                    (f, counter, neighbor, path + [neighbor], new_g)
                )
        
        # No se encontró ruta
        return None, float("inf"), len(self.explored)


class BFSPathFinder:
    """
    Implementación de Búsqueda en Amplitud (Breadth-First Search).
    Explora todos los vecinos antes de avanzar al siguiente nivel.
    """
    
    def __init__(self, nodes: Dict, edges: Dict):
        self.nodes = nodes
        self.edges = edges
        self.explored: List[str] = []
    
    def get_distance(self, node1: str, node2: str) -> float:
        """Calcula distancia real entre dos nodos."""
        n1, n2 = self.nodes[node1], self.nodes[node2]
        return haversine_distance(n1["lat"], n1["lon"], n2["lat"], n2["lon"])
    
    def find_path(self, start: str, goal: str) -> Tuple[Optional[List[str]], float, int]:
        """
        Encuentra una ruta usando BFS.
        
        Returns:
            Tupla con (ruta, costo_total, nodos_explorados)
        """
        self.explored = []
        queue = deque([(start, [start], 0.0)])
        visited = set()
        
        while queue:
            current, path, cost = queue.popleft()
            
            if current in visited:
                continue
            
            visited.add(current)
            self.explored.append(current)
            
            if current == goal:
                return path, cost, len(self.explored)
            
            for neighbor in self.edges.get(current, []):
                if neighbor not in visited:
                    edge_cost = self.get_distance(current, neighbor)
                    queue.append((neighbor, path + [neighbor], cost + edge_cost))
        
        return None, float("inf"), len(self.explored)


class DFSPathFinder:
    """
    Implementación de Búsqueda en Profundidad (Depth-First Search).
    Explora lo más profundo posible antes de retroceder.
    """
    
    def __init__(self, nodes: Dict, edges: Dict):
        self.nodes = nodes
        self.edges = edges
        self.explored: List[str] = []
    
    def get_distance(self, node1: str, node2: str) -> float:
        """Calcula distancia real entre dos nodos."""
        n1, n2 = self.nodes[node1], self.nodes[node2]
        return haversine_distance(n1["lat"], n1["lon"], n2["lat"], n2["lon"])
    
    def find_path(self, start: str, goal: str) -> Tuple[Optional[List[str]], float, int]:
        """
        Encuentra una ruta usando DFS.
        
        Returns:
            Tupla con (ruta, costo_total, nodos_explorados)
        """
        self.explored = []
        stack = [(start, [start], 0.0)]
        visited = set()
        
        while stack:
            current, path, cost = stack.pop()
            
            if current in visited:
                continue
            
            visited.add(current)
            self.explored.append(current)
            
            if current == goal:
                return path, cost, len(self.explored)
            
            for neighbor in self.edges.get(current, []):
                if neighbor not in visited:
                    edge_cost = self.get_distance(current, neighbor)
                    stack.append((neighbor, path + [neighbor], cost + edge_cost))
        
        return None, float("inf"), len(self.explored)