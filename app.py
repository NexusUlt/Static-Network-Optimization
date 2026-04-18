import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

# ==========================================
# 1. 舞台の構築（ミニマリズムの徹底）
# ==========================================
st.set_page_config(page_title="Static Network Optimization", layout="centered")
st.title("粘菌ネットワークの自己組織化")
st.markdown("スライダーを動かし、無駄な経路が淘汰され、最適解（シュタイナー木）が浮かび上がるプロセスを観察してください。")

# ==========================================
# 2. 構造と最終状態の事前演算（負荷の排除）
# ==========================================
@st.cache_data
def calculate_network_evolution():
    # 空間の構築
    G = nx.hexagonal_lattice_graph(6, 6)
    pos = nx.get_node_attributes(G, 'pos')
    nodes = list(G.nodes())
    
    # 基準点（中心の巣）とターゲット（餌）の配置
    center_node = min(nodes, key=lambda n: (pos[n][0]-3)**2 + (pos[n][1]-5)**2)
    sorted_by_dist = sorted(nodes, key=lambda n: -((pos[n][0]-pos[center_node][0])**2 + (pos[n][1]-pos[center_node][1])**2))
    targets = [sorted_by_dist[0], sorted_by_dist[5], sorted_by_dist[18]]
    
    # 粘菌の管の太さ（フラックス）を模倣したエッジの利用回数計算
    edge_flux = {edge: 0 for edge in G.edges()}
    for t in targets:
        path = nx.shortest_path(G, source=center_node, target=t)
        for u, v in zip(path[:-1], path[1:]):
            # 無向グラフとしてエッジの利用回数を加算
            if (u, v) in edge_flux:
                edge_flux[(u, v)] += 1
            elif (v, u) in edge_flux:
                edge_flux[(v, u)] += 1
                
    return G, pos, center_node, targets, edge_flux

G, pos, start_node, targets, edge_flux = calculate_network_evolution()

# ==========================================
# 3. 観測者による時間の操作
# ==========================================
stage = st.slider("進化のプロセス (Evolution Stage)", 0, 100, 0, 1)
t = stage / 100.0  # 0.0 から 1.0 の連続変数として扱う

# ==========================================
# 4. 場の連続的な可視化（描画プロセス）
# ==========================================
# オフホワイトの背景で網膜への刺激を最小化
fig, ax = plt.subplots(figsize=(10, 10), facecolor='#FAFAFA')
ax.set_aspect('equal')
ax.axis('off')

# 色の定義（低コントラストなグレーから、深いインディゴブルーへ）
color_base = mcolors.to_rgba('#CCCCCC')  # 初期状態の無機質なグレー
color_opt = mcolors.to_rgba('#1F4E79')   # 最適化された生存ルート

# エッジ（線）の描画
for edge in G.edges():
    flux = edge_flux[edge]
    
    if flux > 0:
        # 最短経路に含まれる線：時間が進むにつれて太く、青く、濃くなる
        # flux（利用回数）が多い幹ほど太くなる構造
        w = (1 - t) * 1.5 + t * (2.0 + 1.5 * flux)
        a = (1 - t) * 0.4 + t * (0.6 + 0.15 * flux)
        
        # RGB値の線形補間
        c = (
            (1 - t) * color_base[0] + t * color_opt[0],
            (1 - t) * color_base[1] + t * color_opt[1],
            (1 - t) * color_base[2] + t * color_opt[2],
            min(a, 1.0)
        )
    else:
        # 無駄な経路：時間が進むにつれて細く、透明になり消失する（淘汰）
        w = (1 - t) * 1.5
        a = (1 - t) * 0.4
        c = (color_base[0], color_base[1], color_base[2], a)
        
    if a > 0.01:  # 完全に透明なものは描画処理をスキップ
        nx.draw_networkx_edges(G, pos, edgelist=[edge], ax=ax, width=w, edge_color=[c])

# ノード（交点）の描画
node_alpha = (1 - t) * 0.5
if node_alpha > 0.01:
    normal_nodes = set(G.nodes()) - {start_node} - set(targets)
    nx.draw_networkx_nodes(G, pos, nodelist=list(normal_nodes), ax=ax, node_size=15, node_color='#DDDDDD', alpha=node_alpha)

# 起点（巣）と終点（餌）の強調表示
nx.draw_networkx_nodes(G, pos, nodelist=[start_node], ax=ax, node_size=150 + 50*t, node_color='#D35400', alpha=0.85, label='Nest')
nx.draw_networkx_nodes(G, pos, nodelist=targets, ax=ax, node_size=100 + 40*t, node_color='#2980B9', alpha=0.85, label='Food')

# ノイズとなる凡例や枠線を排除
plot_placeholder = st.empty()
plot_placeholder.pyplot(fig)