import random

# ================= CONFIG =================
POPULATION_SIZE = 150
GENERATIONS = 500
MUTATION_RATE = 0.1
ELITE_SIZE = 10
TOURNAMENT_SIZE = 4
# ==========================================


# ---- tinh chi phi ----
def route_cost(route, dist):
    return sum(dist[route[i]][route[i+1]] for i in range(len(route)-1))


# ---- greedy khoi tao tot hon random ----
def greedy_route(dist):
    n = len(dist)
    remaining = set(range(1, n))
    route = [0]
    current = 0

    while remaining:
        nxt = min(remaining, key=lambda x: dist[current][x])
        route.append(nxt)
        remaining.remove(nxt)
        current = nxt

    return route


# ---- tao ca the ----
def create_individual(n, dist):
    # 50% greedy, 50% random
    if random.random() < 0.5:
        return greedy_route(dist)

    route = list(range(1, n))
    random.shuffle(route)
    return [0] + route


# ---- khoi tao population ----
def init_population(n, dist):
    return [create_individual(n, dist) for _ in range(POPULATION_SIZE)]


# ---- tournament selection ----
def select_parent(population, dist):
    candidates = random.sample(population, TOURNAMENT_SIZE)
    return min(candidates, key=lambda r: route_cost(r, dist))


# ---- lai ghep ----
def crossover(p1, p2):
    size = len(p1)
    start, end = sorted(random.sample(range(1, size), 2))

    child = [-1] * size
    child[0] = 0

    child[start:end] = p1[start:end]

    p2_idx = 1
    for i in range(1, size):
        if child[i] == -1:
            while p2[p2_idx] in child:
                p2_idx += 1
            child[i] = p2[p2_idx]

    return child


# ---- dot bien ----
def mutate(route):
    if random.random() < MUTATION_RATE:
        i, j = random.sample(range(1, len(route)), 2)
        route[i], route[j] = route[j], route[i]


# ---- 2-opt ----
def two_opt(route, dist):
    best = route
    best_cost = route_cost(best, dist)
    improved = True

    while improved:
        improved = False
        for i in range(1, len(best)-2):
            for j in range(i+2, len(best)):
                new_route = best[:]
                new_route[i:j] = reversed(new_route[i:j])

                new_cost = route_cost(new_route, dist)

                if new_cost < best_cost:
                    best = new_route
                    best_cost = new_cost
                    improved = True
                    break
            if improved:
                break

    return best


# ---- ham chinh ----
def optimize_route(distance_matrix):
    n = len(distance_matrix)

    population = init_population(n, distance_matrix)

    best_route = None
    best_cost = float("inf")

    for gen in range(GENERATIONS):
        population.sort(key=lambda r: route_cost(r, distance_matrix))

        # cap nhat best
        if route_cost(population[0], distance_matrix) < best_cost:
            best_route = population[0]
            best_cost = route_cost(best_route, distance_matrix)

        # giu elite
        new_population = population[:ELITE_SIZE]

        while len(new_population) < POPULATION_SIZE:
            p1 = select_parent(population, distance_matrix)
            p2 = select_parent(population, distance_matrix)

            child = crossover(p1, p2)
            mutate(child)

            new_population.append(child)

        population = new_population

    # local optimization
    final_route = two_opt(best_route, distance_matrix)

    return final_route