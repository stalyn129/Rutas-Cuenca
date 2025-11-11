"""
Aplicación Streamlit para Optimización de Rutas en Cuenca
Implementa A*, BFS y DFS con visualización interactiva
"""
import streamlit as st
from streamlit_folium import st_folium
import time
import pandas as pd
from typing import Dict, List

from src.graph_data import CUENCA_NODES, GRAPH_EDGES, CUENCA_CENTER
from src.algorithms import AStarPathFinder, BFSPathFinder, DFSPathFinder
from src.visualization import (
    create_base_map, 
    add_all_nodes, 
    add_route_to_map,
    add_comparison_routes,
    add_legend
)

# ============================================================================
# CONFIGURACIÓN DE LA PÁGINA
# ============================================================================

st.set_page_config(
    page_title="Optimizador de Rutas - Cuenca",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# ESTILOS CSS PERSONALIZADOS
# ============================================================================

st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #17a2b8;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# INICIALIZACIÓN DE SESIÓN
# ============================================================================

if 'pathfinders' not in st.session_state:
    st.session_state.pathfinders = {
        'A*': AStarPathFinder(CUENCA_NODES, GRAPH_EDGES),
        'BFS': BFSPathFinder(CUENCA_NODES, GRAPH_EDGES),
        'DFS': DFSPathFinder(CUENCA_NODES, GRAPH_EDGES)
    }

# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def format_distance(distance_km: float) -> str:
    """Formatea la distancia en km o metros según corresponda."""
    if distance_km < 1:
        return f"{distance_km * 1000:.0f} m"
    return f"{distance_km:.2f} km"

def calculate_route(algorithm: str, start: str, goal: str) -> Dict:
    """Calcula la ruta usando el algoritmo especificado."""
    pathfinder = st.session_state.pathfinders[algorithm]
    
    start_time = time.time()
    path, cost, explored = pathfinder.find_path(start, goal)
    execution_time = time.time() - start_time
    
    return {
        'path': path,
        'cost': cost,
        'explored': explored,
        'time': execution_time
    }

# ============================================================================
# INTERFAZ PRINCIPAL
# ============================================================================

# Encabezado
st.markdown('<p class="main-header">🗺️ Optimizador de Rutas - Ciudad de Cuenca</p>', 
            unsafe_allow_html=True)

st.markdown("""
<div class="info-box">
    <b>🎯 Objetivo:</b> Encontrar la ruta más corta entre dos puntos de interés 
    en Cuenca utilizando diferentes algoritmos de búsqueda.
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ============================================================================
# SIDEBAR - CONFIGURACIÓN
# ============================================================================

with st.sidebar:
    st.header("⚙️ Configuración de Ruta")
    
    # Selector de punto de inicio
    start_point = st.selectbox(
        "📍 Punto de Inicio",
        options=sorted(CUENCA_NODES.keys()),
        index=sorted(CUENCA_NODES.keys()).index("Parque Calderón")
    )
    
    # Selector de punto de destino
    goal_point = st.selectbox(
        "🎯 Punto de Destino",
        options=sorted(CUENCA_NODES.keys()),
        index=sorted(CUENCA_NODES.keys()).index("Mirador de Turi")
    )
    
    st.markdown("---")
    
    # Selector de algoritmos
    st.subheader("🔍 Algoritmos a Comparar")
    
    use_astar = st.checkbox("A* (Búsqueda Informada)", value=True)
    use_bfs = st.checkbox("BFS (Búsqueda en Amplitud)", value=True)
    use_dfs = st.checkbox("DFS (Búsqueda en Profundidad)", value=False)
    
    st.markdown("---")
    
    # Botón de cálculo
    calculate_button = st.button("🚀 Calcular Rutas", type="primary", use_container_width=True)
    
    # Validación
    if start_point == goal_point:
        st.error("⚠️ El punto de inicio y destino deben ser diferentes")
        calculate_button = False
    
    if not (use_astar or use_bfs or use_dfs):
        st.warning("⚠️ Selecciona al menos un algoritmo")
        calculate_button = False
    
    st.markdown("---")
    
    # Información adicional
    with st.expander("ℹ️ Información del Proyecto"):
        st.write(f"""
        **Total de Nodos:** {len(CUENCA_NODES)}
        
        **Algoritmos Implementados:**
        - **A*:** Búsqueda informada con heurística
        - **BFS:** Búsqueda en amplitud
        - **DFS:** Búsqueda en profundidad
        
        **Heurística:** Distancia Euclidiana
        
        **Función de Costo:** Distancia Haversine
        """)

# ============================================================================
# ÁREA PRINCIPAL - RESULTADOS Y MAPA
# ============================================================================

# Si se presiona el botón de calcular
if calculate_button:
    
    # Contenedor de progreso
    progress_container = st.empty()
    progress_container.info("🔄 Calculando rutas...")
    
    # Calcular rutas para los algoritmos seleccionados
    results = {}
    algorithms_to_run = []
    
    if use_astar:
        algorithms_to_run.append('A*')
    if use_bfs:
        algorithms_to_run.append('BFS')
    if use_dfs:
        algorithms_to_run.append('DFS')
    
    for algo in algorithms_to_run:
        results[algo] = calculate_route(algo, start_point, goal_point)
    
    progress_container.empty()
    
    # ============================================================================
    # SECCIÓN DE RESULTADOS
    # ============================================================================
    
    st.subheader("📊 Resultados de la Búsqueda")
    
    # Crear columnas para métricas
    cols = st.columns(len(algorithms_to_run))
    
    for idx, (algo, result) in enumerate(results.items()):
        with cols[idx]:
            st.markdown(f"### {algo}")
            
            if result['path']:
                st.metric("Distancia Total", format_distance(result['cost']))
                st.metric("Nodos Explorados", result['explored'])
                st.metric("Tiempo de Ejecución", f"{result['time']*1000:.2f} ms")
                st.metric("Pasos en la Ruta", len(result['path']))
            else:
                st.error("❌ No se encontró ruta")
    
    st.markdown("---")
    
    # ============================================================================
    # TABLA COMPARATIVA
    # ============================================================================
    
    st.subheader("📈 Comparación de Algoritmos")
    
    comparison_data = []
    for algo, result in results.items():
        if result['path']:
            comparison_data.append({
                'Algoritmo': algo,
                'Distancia (km)': f"{result['cost']:.3f}",
                'Nodos Explorados': result['explored'],
                'Tiempo (ms)': f"{result['time']*1000:.2f}",
                'Pasos': len(result['path'])
            })
    
    if comparison_data:
        df_comparison = pd.DataFrame(comparison_data)
        st.dataframe(df_comparison, use_container_width=True, hide_index=True)
        
        # Identificar el mejor algoritmo
        best_algo = min(results.items(), key=lambda x: x[1]['cost'] if x[1]['path'] else float('inf'))
        
        st.markdown(f"""
        <div class="success-box">
            <b>🏆 Mejor Algoritmo:</b> {best_algo[0]} con una distancia de 
            {format_distance(best_algo[1]['cost'])}
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ============================================================================
    # DETALLES DE LAS RUTAS
    # ============================================================================
    
    st.subheader("🛣️ Detalles de las Rutas")
    
    tabs = st.tabs(algorithms_to_run)
    
    for idx, (algo, result) in enumerate(results.items()):
        with tabs[idx]:
            if result['path']:
                st.write(f"**Ruta completa ({len(result['path'])} pasos):**")
                
                # Mostrar ruta como texto
                route_text = " → ".join(result['path'])
                st.info(route_text)
                
                # Mostrar distancias parciales
                st.write("**Distancias parciales:**")
                
                distances = []
                for i in range(len(result['path']) - 1):
                    node1 = result['path'][i]
                    node2 = result['path'][i + 1]
                    
                    n1 = CUENCA_NODES[node1]
                    n2 = CUENCA_NODES[node2]
                    
                    from src.algorithms import haversine_distance
                    dist = haversine_distance(n1['lat'], n1['lon'], n2['lat'], n2['lon'])
                    
                    distances.append({
                        'Desde': node1,
                        'Hasta': node2,
                        'Distancia': format_distance(dist)
                    })
                
                df_distances = pd.DataFrame(distances)
                st.dataframe(df_distances, use_container_width=True, hide_index=True)
            else:
                st.error("No se encontró una ruta válida")
    
    st.markdown("---")
    
    # ============================================================================
    # MAPA INTERACTIVO
    # ============================================================================
    
    st.subheader("🗺️ Visualización en Mapa")
    
    # Crear mapa base
    m = create_base_map(
        center_lat=CUENCA_CENTER['lat'],
        center_lon=CUENCA_CENTER['lon'],
        zoom=13
    )
    
    # Añadir todos los nodos
    m = add_all_nodes(m, CUENCA_NODES, highlight_nodes=[start_point, goal_point])
    
    # Añadir rutas al mapa
    routes_for_map = {algo: result['path'] for algo, result in results.items() if result['path']}
    m = add_comparison_routes(m, CUENCA_NODES, routes_for_map)
    
    # Añadir leyenda
    m = add_legend(m, list(routes_for_map.keys()))
    
    # Mostrar mapa
    st_folium(m, width=None, height=600)
    
    st.markdown("---")
    
    # ============================================================================
    # ANÁLISIS Y CONCLUSIONES
    # ============================================================================
    
    with st.expander("📝 Análisis y Conclusiones", expanded=True):
        st.write("""
        ### Observaciones:
        
        1. **A* (Algoritmo Informado):**
           - Utiliza una función heurística para guiar la búsqueda
           - Generalmente encuentra la ruta óptima más rápido
           - Explora menos nodos que los algoritmos no informados
        
        2. **BFS (Búsqueda en Amplitud):**
           - Explora todos los nodos a cada nivel antes de avanzar
           - Garantiza encontrar la ruta más corta en grafos no ponderados
           - Puede explorar muchos nodos innecesarios
        
        3. **DFS (Búsqueda en Profundidad):**
           - Explora lo más profundo posible antes de retroceder
           - No garantiza la ruta óptima
           - Puede ser más rápido en algunos casos, pero menos eficiente
        
        ### Conclusión:
        El algoritmo A* es generalmente superior para problemas de optimización de rutas
        porque combina la completitud de BFS con la eficiencia de una búsqueda dirigida.
        """)

else:
    # ============================================================================
    # VISTA INICIAL (SIN CÁLCULOS)
    # ============================================================================
    
    st.subheader("🗺️ Mapa de Cuenca - Puntos de Interés")
    
    # Crear mapa con todos los puntos
    m = create_base_map(
        center_lat=CUENCA_CENTER['lat'],
        center_lon=CUENCA_CENTER['lon'],
        zoom=13
    )
    
    m = add_all_nodes(m, CUENCA_NODES)
    
    st_folium(m, width=None, height=600)
    
    st.info("👆 Selecciona los puntos de inicio y destino en el panel lateral y presiona 'Calcular Rutas'")
    
    # Mostrar tabla de puntos de interés
    st.subheader("📍 Puntos de Interés Disponibles")
    
    poi_data = []
    for name, data in CUENCA_NODES.items():
        poi_data.append({
            'Nombre': name,
            'Descripción': data['descripcion'],
            'Latitud': f"{data['lat']:.5f}",
            'Longitud': f"{data['lon']:.5f}"
        })
    
    df_poi = pd.DataFrame(poi_data)
    st.dataframe(df_poi, use_container_width=True, hide_index=True)

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>🎓 Proyecto de Optimización de Rutas | Universidad de Cuenca</p>
    <p>Algoritmo A* y Búsqueda en Grafos | 2024</p>
</div>
""", unsafe_allow_html=True)