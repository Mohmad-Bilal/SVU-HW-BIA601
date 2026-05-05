
import random
from typing import List, Dict, Tuple
from copy import deepcopy


class Chromosome:

    
    def __init__(self, genes: List[int], fitness: float = 0):

        self.genes = genes  
        self.fitness = fitness
    
    def __repr__(self):
        return f"Chromosome(genes={self.genes}, fitness={self.fitness:.2f})"
    
    def copy(self):
       
        return Chromosome(self.genes.copy(), self.fitness)


class GeneticAlgorithmEngine:

    
    def __init__(
        self,
        population_size: int = 50,
        genome_length: int = 5,  
        generations: int = 20,
        mutation_rate: float = 0.15,
        crossover_rate: float = 0.8,
        elite_size: int = 5
    ):

        self.population_size = population_size
        self.genome_length = genome_length
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.elite_size = elite_size
        
        self.population = []
        self.best_solution = None
        self.evolution_history = []
    
    def initialize_population(
        self,
        all_product_ids: List[int]
    ):

        self.all_products = all_product_ids.copy()
        self.population = []
        
        for _ in range(self.population_size):
           
            genes = random.sample(
                self.all_products,
                min(self.genome_length, len(self.all_products))
            )
            chromosome = Chromosome(genes)
            self.population.append(chromosome)
    
    def calculate_fitness(
        self,
        chromosome: Chromosome,
        user_behavior_scores: Dict[int, float]
    ) -> float:

        total_score = 0.0
        for product_id in chromosome.genes:
            
            score = user_behavior_scores.get(product_id, 0)
            total_score += score
        
        return total_score
    
    def evaluate_population(
        self,
        user_behavior_scores: Dict[int, float]
    ):

        for chromosome in self.population:
            chromosome.fitness = self.calculate_fitness(
                chromosome,
                user_behavior_scores
            )
        
     
        self.population.sort(key=lambda x: x.fitness, reverse=True)
        
      
        self.best_solution = self.population[0].copy()
    
    def selection_tournament(self, tournament_size: int = 3) -> Chromosome:

        tournament = random.sample(self.population, tournament_size)
      
        return max(tournament, key=lambda x: x.fitness).copy()
    
    def crossover(
        self,
        parent1: Chromosome,
        parent2: Chromosome
    ) -> Tuple[Chromosome, Chromosome]:

        if random.random() > self.crossover_rate:
         
            return parent1.copy(), parent2.copy()
        
        
        if len(parent1.genes) <= 1:
            return parent1.copy(), parent2.copy()
        
        crossover_point = random.randint(1, len(parent1.genes) - 1)
        
        
        child1_genes = parent1.genes[:crossover_point] + parent2.genes[crossover_point:]
        child2_genes = parent2.genes[:crossover_point] + parent1.genes[crossover_point:]
        
      
        child1_genes = self._remove_duplicates(child1_genes)
        child2_genes = self._remove_duplicates(child2_genes)
        
        return Chromosome(child1_genes), Chromosome(child2_genes)
    
    def mutation(self, chromosome: Chromosome) -> Chromosome:

        mutated = chromosome.copy()
        
        if random.random() < self.mutation_rate:
          
            mutation_pos = random.randint(0, len(mutated.genes) - 1)
            
          
            available_products = [
                p for p in self.all_products 
                if p not in mutated.genes
            ]
            
            if available_products:
                mutated.genes[mutation_pos] = random.choice(available_products)
        
        return mutated
    
    def _remove_duplicates(self, gene_list: List[int]) -> List[int]:

        seen = set()
        unique = []
        
        for gene in gene_list:
            if gene not in seen:
                unique.append(gene)
                seen.add(gene)
        
       
        while len(unique) < self.genome_length:
            candidate = random.choice(self.all_products)
            if candidate not in seen:
                unique.append(candidate)
                seen.add(candidate)
        
        return unique[:self.genome_length]
    
    def evolve(
        self,
        user_behavior_scores: Dict[int, float]
    ) -> List[int]:

        self.evolution_history = []
        
        for generation in range(self.generations):
           
            self.evaluate_population(user_behavior_scores)
            
           
            best_fitness = self.population[0].fitness
            self.evolution_history.append({
                'generation': generation,
                'best_fitness': best_fitness,
                'avg_fitness': sum(c.fitness for c in self.population) / len(self.population)
            })
            
           
            elite = [c.copy() for c in self.population[:self.elite_size]]
            
            new_population = elite  
            
            while len(new_population) < self.population_size:
               
                parent1 = self.selection_tournament()
                parent2 = self.selection_tournament()
                
               
                child1, child2 = self.crossover(parent1, parent2)
                
               
                child1 = self.mutation(child1)
                child2 = self.mutation(child2)
                
                new_population.append(child1)
                if len(new_population) < self.population_size:
                    new_population.append(child2)
            
            
            self.population = new_population[:self.population_size]
        
       
        self.evaluate_population(user_behavior_scores)
        
        return self.population[0].genes
    
    def get_best_solution(self) -> List[int]:
     
        if self.best_solution:
            return self.best_solution.genes
        return []
    
    def get_evolution_stats(self) -> List[Dict]:
        
        return self.evolution_history


class RecommendationGA:

    
    def __init__(
        self,
        all_product_ids: List[int],
        recommendation_count: int = 5,
        population_size: int = 50,
        generations: int = 20
    ):

        self.all_product_ids = all_product_ids
        self.recommendation_count = recommendation_count
        
        self.ga = GeneticAlgorithmEngine(
            population_size=population_size,
            genome_length=recommendation_count,
            generations=generations,
            mutation_rate=0.15,
            crossover_rate=0.8,
            elite_size=max(3, population_size // 10)
        )
        self.ga.initialize_population(all_product_ids)
    
    def get_recommendations(
        self,
        user_behavior_scores: Dict[int, float]
    ) -> List[int]:

        recommendations = self.ga.evolve(user_behavior_scores)
        return recommendations[:self.recommendation_count]
