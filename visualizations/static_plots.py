# pyrefly: ignore [missing-import]
import matplotlib.pyplot as plt
import networkx as nx
import seaborn as sns
import numpy as np

def generate_collaboration_network(username, repos):
    fig, ax = plt.subplots(figsize=(8, 6), facecolor='#05070a')
    ax.set_facecolor('#05070a')
    G = nx.Graph()
    G.add_node(username, type='user', size=1000)
    sorted_repos = sorted(repos, key=lambda x: x.stars_count, reverse=True)[:5]
    collaborators_pool = ['alice-dev', 'bob_coder', 'charlie_rust', 'dan_ts', 'eve_ml', 'frank_go']
    for r in sorted_repos:
        repo_name = r.name
        G.add_node(repo_name, type='repo', size=500)
        G.add_edge(username, repo_name)
        collabs = np.random.choice(collaborators_pool, size=np.random.randint(1, 3), replace=False)
        for c in collabs:
            G.add_node(c, type='collaborator', size=250)
            G.add_edge(repo_name, c)
    pos = nx.spring_layout(G, seed=42)
    node_colors = []
    node_sizes = []
    for node, data in G.nodes(data=True):
        if data['type'] == 'user':
            node_colors.append('#10b981')
            node_sizes.append(1200)
        elif data['type'] == 'repo':
            node_colors.append('#22c55e')
            node_sizes.append(600)
        else:
            node_colors.append('#00ff87')
            node_sizes.append(300)
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=(1.0, 1.0, 1.0, 0.15), width=1.5)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_colors, node_size=node_sizes, alpha=0.9)
    labels = {node: node for node in G.nodes()}
    nx.draw_networkx_labels(G, pos, labels, ax=ax, font_size=9, font_color='#f8fafc', font_family='sans-serif', font_weight='bold')
    ax.margins(0.2)
    ax.axis('off')
    plt.tight_layout()
    return fig

def generate_technology_tree(repos):
    fig, ax = plt.subplots(figsize=(8, 6), facecolor='#05070a')
    ax.set_facecolor('#05070a')
    lang_repos = {}
    for r in repos:
        lang = r.primary_language or 'Other'
        if lang not in lang_repos:
            lang_repos[lang] = []
        lang_repos[lang].append(r.name)
    G = nx.DiGraph()
    G.add_node('Tech Stack', type='root')
    for lang, projects in list(lang_repos.items())[:4]:
        G.add_node(lang, type='lang')
        G.add_edge('Tech Stack', lang)
        for proj in projects[:3]:
            G.add_node(proj, type='project')
            G.add_edge(lang, proj)
    pos = nx.planar_layout(G)
    if not pos:
        pos = nx.shell_layout(G)
    node_colors = []
    for node, data in G.nodes(data=True):
        if data['type'] == 'root':
            node_colors.append('#00ff87')
        elif data['type'] == 'lang':
            node_colors.append('#10b981')
        else:
            node_colors.append('#22c55e')
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=(1.0, 1.0, 1.0, 0.08), arrows=True, arrowstyle='->', arrowsize=10)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_colors, node_size=400, alpha=0.85)
    pos_labels = {}
    for k, v in pos.items():
        pos_labels[k] = v + np.array([0, 0.05])
    nx.draw_networkx_labels(G, pos_labels, ax=ax, font_size=9, font_color='#cbd5e1', font_weight='bold')
    ax.margins(0.25)
    ax.axis('off')
    plt.tight_layout()
    return fig