from collections import deque
import copy
import sys
import matplotlib.pyplot as plt
import networkx as nx


def bfs(capacity_matrix, flow_matrix, source, sink, parent):
    """
    Пошук збільшуючого шляху за допомогою алгоритму пошуку в ширину (BFS).

    Args:
        capacity_matrix: матриця пропускних здатностей
        flow_matrix: матриця поточних потоків
        source: вершина-джерело
        sink: вершина-стік
        parent: список батьківських вершин для відновлення шляху

    Returns:
        True, якщо знайдено збільшуючий шлях, інакше False
    """
    visited = [False] * len(capacity_matrix)
    queue = deque([source])
    visited[source] = True

    while queue:
        current_node = queue.popleft()

        for neighbor in range(len(capacity_matrix)):
            # Перевірка наявності залишкової пропускної здатності
            residual_capacity = (capacity_matrix[current_node][neighbor] -
                                 flow_matrix[current_node][neighbor])

            if not visited[neighbor] and residual_capacity > 0:
                parent[neighbor] = current_node
                visited[neighbor] = True
                if neighbor == sink:
                    return True
                queue.append(neighbor)

    return False


def find_max_flow(capacity_matrix, num_nodes, source, sink):
    """
    Знаходження максимального потоку від джерела до стоку.

    Args:
        capacity_matrix: матриця пропускних здатностей
        num_nodes: кількість вершин у графі
        source: вершина-джерело
        sink: вершина-стік

    Returns:
        Значення максимального потоку
    """
    flow_matrix = [[0] * num_nodes for _ in range(num_nodes)]
    parent = [-1] * num_nodes
    max_flow = 0

    # Поки існує збільшуючий шлях, додаємо потік
    while bfs(capacity_matrix, flow_matrix, source, sink, parent):
        # Знаходимо мінімальну пропускну здатність уздовж знайденого шляху (вузьке місце)
        path_flow = float("Inf")
        current_node = sink

        while current_node != source:
            previous_node = parent[current_node]
            path_flow = min(
                path_flow,
                capacity_matrix[previous_node][current_node]
                - flow_matrix[previous_node][current_node],
            )
            current_node = previous_node

        # Оновлюємо потік уздовж шляху, враховуючи зворотний потік
        current_node = sink
        while current_node != source:
            previous_node = parent[current_node]
            flow_matrix[previous_node][current_node] += path_flow
            flow_matrix[current_node][previous_node] -= path_flow
            current_node = previous_node

        max_flow += path_flow

    return max_flow


def edmonds_karp(capacity_matrix, sources, sinks):
    """
    Алгоритм Едмондса-Карпа для знаходження максимального потоку в мережі.

    Args:
        capacity_matrix: матриця пропускних здатностей
        sources: діапазон індексів вершин-джерел [початок, кінець]
        sinks: діапазон індексів вершин-стоків [початок, кінець]

    Returns:
        Кортеж (максимальний_потік, матриця_потоків_між_джерелами_та_стоками)
    """
    # Додаємо суперджерело (на початку) та суперстік (в кінці)
    num_nodes = len(capacity_matrix)
    capacity_matrix.insert(0, [0] * num_nodes)
    capacity_matrix.append([0] * num_nodes)
    for capacity in capacity_matrix:
        capacity.append(0)
        capacity.insert(0, 0)

    num_nodes += 2

    # З'єднуємо суперджерело з усіма вихідними терміналами
    for i in range(1 + sources[0], sources[1] + 2):
        capacity_matrix[0][i] = sys.maxsize

    # З'єднуємо всі кінцеві магазини з суперстоком
    for i in range(sinks[0], sinks[1] + 1):
        capacity_matrix[i + 1][num_nodes - 1] = sys.maxsize

    results = [
        [0] * (1 + sinks[1] - sinks[0]) for _ in range(1 + sources[1] - sources[0])
    ]

    # Обчислюємо максимальний потік від кожного терміналу до кожного магазину
    for _source in range(1, sources[1] - sources[0] + 2):
        for _sink in range(1, sinks[1] - sinks[0] + 2):
            source = sources[0] + _source
            sink = sinks[0] + _sink

            max_flow = find_max_flow(capacity_matrix, num_nodes, source, sink)
            results[_source - 1][_sink - 1] = max_flow

    # Обчислюємо загальний максимальний потік від суперджерела до суперстоку
    max_total_flow = find_max_flow(
        capacity_matrix, num_nodes, 0, num_nodes - 1)

    return max_total_flow, results


# Матриця пропускних здатностей логістичної мережі
# Рядки/Стовпці: Т1, Т2, С1, С2, С3, С4, М1-М14
capacity_matrix = [
    [0, 0, 25, 20, 15, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Термінал 1
    [0, 0, 0, 10, 15, 30, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Термінал 2
    [0, 0, 0, 0, 0, 0, 15, 10, 20, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Склад 1
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 15, 10, 25, 0, 0, 0, 0, 0, 0, 0, 0],  # Склад 2
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 20, 15, 10, 0, 0, 0, 0, 0],  # Склад 3
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 20, 10, 15, 5, 10],  # Склад 4
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 1
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 2
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 3
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 4
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 5
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 6
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 7
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 8
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 9
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 10
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 11
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 12
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 13
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # Магазин 14
]


def print_results(results):
    """
    Виведення результатів розподілу потоків у табличному форматі.

    Args:
        results: матриця потоків між терміналами та магазинами
    """
    print("-" * 40)
    print(f"| {"Термінал":<10} | {"Магазин":<10} | {"Потік":<10} |")
    print("-" * 40)

    for i, result in enumerate(results):
        for j, store in enumerate(result):
            print(
                f"| {f"Термінал {i+1}":<10} | {f"Магазин {j+1}":<10} | {store:<10} |")
    print("-" * 40)


def build_graph(store_names, store_flows):
    """
    Побудова стовпчикової діаграми розподілу потоків по магазинах.

    Args:
        store_names: список назв магазинів
        store_flows: список значень потоків для кожного магазину
    """
    plt.figure(figsize=(12, 6))
    bars = plt.bar(store_names, store_flows,
                   color='skyblue', edgecolor='black')
    plt.xlabel('Магазини')
    plt.ylabel('Потік')
    plt.title('Розподіл максимального потоку по магазинах')
    plt.xticks(rotation=45)
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()

    # Підписи значень на стовпцях
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, height,
                 f'{int(height)}', ha='center', va='bottom')

    plt.show()


def build_graph_terminal(store_flows):
    """
    Побудова графа логістичної мережі з терміналами, складами та магазинами.

    Args:
        store_flows: список значень потоків для кожного магазину
    """
    G = nx.DiGraph()

    # Визначаємо вершини графа
    terminals = ["Термінал 1", "Термінал 2"]
    warehouses = ["Склад 1", "Склад 2", "Склад 3", "Склад 4"]
    stores = [f"Магазин {i+1}" for i in range(14)]
    all_nodes = terminals + warehouses + stores

    G.add_nodes_from(all_nodes)

    # Визначаємо ребра з вагами (пропускними здатностями)
    edges = [
        ("Термінал 1", "Склад 1", 25),
        ("Термінал 1", "Склад 2", 20),
        ("Термінал 1", "Склад 3", 15),
        ("Термінал 2", "Склад 2", 10),
        ("Термінал 2", "Склад 3", 15),
        ("Термінал 2", "Склад 4", 30),

        ("Склад 1", "Магазин 1", store_flows[0]),
        ("Склад 1", "Магазин 2", store_flows[1]),
        ("Склад 1", "Магазин 3", store_flows[2]),

        ("Склад 2", "Магазин 4", store_flows[3]),
        ("Склад 2", "Магазин 5", store_flows[4]),
        ("Склад 2", "Магазин 6", store_flows[5]),

        ("Склад 3", "Магазин 7", store_flows[6]),
        ("Склад 3", "Магазин 8", store_flows[7]),
        ("Склад 3", "Магазин 9", store_flows[8]),

        ("Склад 4", "Магазин 10", store_flows[9]),
        ("Склад 4", "Магазин 11", store_flows[10]),
        ("Склад 4", "Магазин 12", store_flows[11]),
        ("Склад 4", "Магазин 13", store_flows[12]),
        ("Склад 4", "Магазин 14", store_flows[13]),
    ]

    for (src, dest, weight) in edges:
        G.add_edge(src, dest, weight=weight)

    # Позиції вершин на графі
    pos = {
        "Термінал 1": (3, 2),
        "Термінал 2": (4, 2),
        "Склад 1": (2, 1),
        "Склад 2": (5, 1),
        "Склад 3": (2, 3),
        "Склад 4": (5, 3),
        "Магазин 1": (1, 0),
        "Магазин 2": (2, 0),
        "Магазин 3": (3, 0),
        "Магазин 4": (4, 0),
        "Магазин 5": (5, 0),
        "Магазин 6": (6, 0),
        "Магазин 7": (0, 4),
        "Магазин 8": (1, 4),
        "Магазин 9": (2, 4),
        "Магазин 10": (3, 4),
        "Магазин 11": (4, 4),
        "Магазин 12": (5, 4),
        "Магазин 13": (6, 4),
        "Магазин 14": (7, 4),
    }

    fig, ax = plt.subplots(figsize=(16, 9))

    # Визначаємо розміри та кольори вершин залежно від їх типу
    node_sizes = []
    node_colors = []
    for node in G.nodes():
        if 'Термінал' in node:
            node_sizes.append(3500)
            node_colors.append('lightcoral')
        elif 'Склад' in node:
            node_sizes.append(3000)
            node_colors.append('lightgreen')
        else:
            node_sizes.append(3200)
            node_colors.append('skyblue')

    # Малюємо вершини
    nx.draw_networkx_nodes(G, pos, node_size=node_sizes, node_color=node_colors,
                           node_shape='o', alpha=0.9, ax=ax)

    # Малюємо ребра
    nx.draw_networkx_edges(G, pos, arrows=True, arrowsize=20,
                           edge_color='gray', width=2, ax=ax)

    # Додаємо підписи вершин
    nx.draw_networkx_labels(G, pos, font_size=9, font_weight='bold',
                            font_family='Arial', ax=ax,
                            bbox=dict(boxstyle='round,pad=0.3', facecolor='white',
                                      edgecolor='none', alpha=0.8))

    # Додаємо ваги ребер
    edge_labels = {(u, v): d['weight'] for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels,
                                 font_color='red', font_weight='bold',
                                 font_family='Arial', font_size=10)

    fig.suptitle("Логістична мережа максимального потоку (граф з вагами)",
                 fontsize=16, fontweight='bold', y=0.98)
    ax.axis('off')
    plt.subplots_adjust(top=0.93, bottom=0.05, left=0.05, right=0.95)
    plt.show()


if __name__ == "__main__":
    # Створюємо копію матриці для збереження оригінальних даних
    capacity_matrix_copy = copy.deepcopy(capacity_matrix)

    # Обчислюємо максимальний потік:
    # [0, 1] - індекси термінальних вершин (Термінал 1, Термінал 2)
    # [6, 19] - індекси кінцевих вершин (Магазин 1-14)
    total_flow, results = edmonds_karp(capacity_matrix_copy, [0, 1], [6, 19])

    print(f"\n{'='*80}")
    print(f"{'РЕЗУЛЬТАТИ РОБОТИ АЛГОРИТМУ ЕДМОНДСА-КАРПА':^80}")
    print(f"{'='*80}\n")
    print(f"Максимальний потік: {total_flow} одиниць\n")

    # Формуємо дані для візуалізації
    store_names = [f'Магазин {i+1}' for i in range(14)]
    store_flows = [results[0][i] + results[1][i] for i in range(14)]

    # Виводимо детальні результати
    print_results(results)

    terminal_1_total = sum(results[0])
    terminal_2_total = sum(results[1])
    print(f"\n🚛 Розподіл по терміналах:")
    print(f"   • Термінал 1: {terminal_1_total} од.")
    print(f"   • Термінал 2: {terminal_2_total} од.")

    # Будуємо графи логістичної мережі
    print("📈 Побудова візуалізацій...")
    build_graph_terminal(store_flows)
    build_graph(store_names, store_flows)
