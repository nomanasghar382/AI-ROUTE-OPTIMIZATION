import random
from data.database import road_network
from .common import calculate_path_cost


def run_genetic_algorithm(start, goal, pop_size=20, generations=50):
    """Genetic Algorithm (Evolutionary Search)"""

    def generate_random_path(start_node, goal_node, max_steps=30):
        curr = start_node
        rand_path = [curr]
        visited_nodes = {curr}

        while curr != goal_node and len(rand_path) < max_steps:
            valid_neighbors = [
                n for n in road_network.get(curr, {}) if n not in visited_nodes
            ]
            if not valid_neighbors:
                return None
            curr = random.choice(valid_neighbors)
            rand_path.append(curr)
            visited_nodes.add(curr)

        return rand_path if curr == goal_node else None

    nodes_explored = 0
    population = []

    attempts = 0
    while len(population) < pop_size and attempts < pop_size * 10:
        path = generate_random_path(start, goal)
        nodes_explored += 1
        if path and path not in population:
            population.append(path)
        attempts += 1

    if not population:
        return None, 0, nodes_explored

    for _ in range(generations):
        population.sort(key=calculate_path_cost)
        survivors = population[:pop_size // 2]
        next_generation = survivors.copy()

        while len(next_generation) < pop_size:
            parent1, parent2 = random.sample(survivors, 2)
            common_cities = set(parent1) & set(parent2)
            common_cities.discard(start)
            common_cities.discard(goal)

            if common_cities:
                intersect = random.choice(list(common_cities))
                idx1 = parent1.index(intersect)
                idx2 = parent2.index(intersect)
                child = parent1[:idx1] + parent2[idx2:]

                if len(child) == len(set(child)):
                    next_generation.append(child)
                    nodes_explored += 1
                    continue

            mutant = generate_random_path(start, goal)
            if mutant:
                next_generation.append(mutant)
                nodes_explored += 1

        population = next_generation

    best_path = min(population, key=calculate_path_cost)
    return best_path, calculate_path_cost(best_path), nodes_explored
