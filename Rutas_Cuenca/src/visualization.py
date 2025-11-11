"""
Funciones para visualización de mapas y rutas usando Folium
"""
import folium
from folium import plugins
from typing import Dict, List, Optional


def create_base_map(center_lat: float = -2.9001, 
                   center_lon: float = -79.0059,
                   zoom: int = 13) -> folium.Map:
    """
    Crea el mapa base de Cuenca con OpenStreetMap.
    
    Args:
        center_lat: Latitud del centro
        center_lon: Longitud del centro
        zoom: Nivel de zoom inicial
    
    Returns:
        Objeto folium.Map
    """
    # Crear mapa base
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=zoom,
        tiles='OpenStreetMap'
    )
    
    # Añadir control de pantalla completa
    plugins.Fullscreen(
        position='topright',
        title='Pantalla completa',
        title_cancel='Salir de pantalla completa',
        force_separate_button=True
    ).add_to(m)
    
    # Añadir mini mapa
    minimap = plugins.MiniMap(toggle_display=True)
    m.add_child(minimap)
    
    return m


def add_all_nodes(map_obj: folium.Map, 
                  nodes: Dict,
                  highlight_nodes: Optional[List[str]] = None) -> folium.Map:
    """
    Añade marcadores de todos los puntos de interés al mapa.
    
    Args:
        map_obj: Mapa de folium
        nodes: Diccionario de nodos
        highlight_nodes: Lista de nodos a resaltar (inicio y fin)
    
    Returns:
        Mapa actualizado
    """
    highlight_nodes = highlight_nodes or []
    
    for name, data in nodes.items():
        # Determinar el color y el ícono según si es un nodo especial
        if name == highlight_nodes[0] if highlight_nodes else False:
            # Nodo de inicio (verde)
            color = 'green'
            icon = 'play'
            prefix = 'fa'
        elif name == highlight_nodes[-1] if len(highlight_nodes) > 1 else False:
            # Nodo de destino (rojo)
            color = 'red'
            icon = 'flag-checkered'
            prefix = 'fa'
        else:
            # Nodos normales (azul)
            color = 'blue'
            icon = 'info-sign'
            prefix = 'glyphicon'
        
        # Crear popup con información
        popup_html = f"""
        <div style="font-family: Arial; width: 200px;">
            <h4 style="margin: 0 0 10px 0; color: #2c3e50;">{name}</h4>
            <p style="margin: 5px 0; font-size: 12px;">
                <b>Descripción:</b><br>{data['descripcion']}
            </p>
            <p style="margin: 5px 0; font-size: 11px; color: #7f8c8d;">
                <b>Coordenadas:</b><br>
                Lat: {data['lat']:.5f}<br>
                Lon: {data['lon']:.5f}
            </p>
        </div>
        """
        
        # Añadir marcador
        folium.Marker(
            location=[data['lat'], data['lon']],
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=name,
            icon=folium.Icon(color=color, icon=icon, prefix=prefix)
        ).add_to(map_obj)
    
    return map_obj


def add_route_to_map(map_obj: folium.Map, 
                     nodes: Dict,
                     path: List[str],
                     color: str = 'blue',
                     weight: int = 5,
                     opacity: float = 0.7,
                     label: str = "Ruta") -> folium.Map:
    """
    Añade una ruta al mapa.
    
    Args:
        map_obj: Mapa de folium
        nodes: Diccionario de nodos
        path: Lista de nombres de nodos que forman la ruta
        color: Color de la línea
        weight: Grosor de la línea
        opacity: Opacidad de la línea
        label: Etiqueta de la ruta
    
    Returns:
        Mapa actualizado
    """
    if not path or len(path) < 2:
        return map_obj
    
    # Crear lista de coordenadas
    coordinates = [[nodes[node]['lat'], nodes[node]['lon']] for node in path]
    
    # Añadir línea de la ruta
    folium.PolyLine(
        locations=coordinates,
        color=color,
        weight=weight,
        opacity=opacity,
        popup=f"{label}: {' → '.join(path)}",
        tooltip=label
    ).add_to(map_obj)
    
    # Añadir flechas direccionales
    plugins.AntPath(
        locations=coordinates,
        color=color,
        weight=weight-1,
        opacity=opacity * 0.6,
        delay=800,
        dash_array=[10, 20]
    ).add_to(map_obj)
    
    return map_obj


def add_comparison_routes(map_obj: folium.Map,
                         nodes: Dict,
                         routes: Dict[str, List[str]]) -> folium.Map:
    """
    Añade múltiples rutas al mapa con diferentes colores para comparación.
    
    Args:
        map_obj: Mapa de folium
        nodes: Diccionario de nodos
        routes: Diccionario con nombre_algoritmo: ruta
    
    Returns:
        Mapa actualizado
    """
    colors = {
        'A*': 'blue',
        'BFS': 'green',
        'DFS': 'orange'
    }
    
    for algo_name, path in routes.items():
        if path:
            color = colors.get(algo_name, 'purple')
            add_route_to_map(
                map_obj, 
                nodes, 
                path, 
                color=color, 
                label=f"Ruta {algo_name}"
            )
    
    return map_obj


def add_legend(map_obj: folium.Map, 
               algorithms_used: List[str]) -> folium.Map:
    """
    Añade una leyenda al mapa.
    
    Args:
        map_obj: Mapa de folium
        algorithms_used: Lista de nombres de algoritmos usados
    
    Returns:
        Mapa actualizado
    """
    colors = {
        'A*': 'blue',
        'BFS': 'green',
        'DFS': 'orange'
    }
    
    legend_html = '''
    <div style="
        position: fixed; 
        bottom: 50px; 
        left: 50px; 
        width: 180px; 
        background-color: white; 
        border:2px solid grey; 
        z-index:9999; 
        font-size:14px;
        padding: 10px;
        border-radius: 5px;
        box-shadow: 0 0 15px rgba(0,0,0,0.2);
    ">
    <h4 style="margin-top:0; margin-bottom:10px;">Leyenda</h4>
    <p style="margin: 5px 0;"><i class="fa fa-play" style="color:green"></i> Inicio</p>
    <p style="margin: 5px 0;"><i class="fa fa-flag-checkered" style="color:red"></i> Destino</p>
    <hr style="margin: 10px 0;">
    '''
    
    for algo in algorithms_used:
        color = colors.get(algo, 'purple')
        legend_html += f'<p style="margin: 5px 0;"><span style="color:{color}; font-weight:bold;">▬▬</span> {algo}</p>'
    
    legend_html += '</div>'
    
    map_obj.get_root().html.add_child(folium.Element(legend_html))
    
    return map_obj