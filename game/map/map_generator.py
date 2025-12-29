"""
Map generation system for branching paths
"""

import random
from typing import List, Optional, Dict
from enum import Enum


class NodeType(Enum):
    """Types of map nodes"""
    BATTLE = "battle"
    TREASURE = "treasure"
    EVENT = "event"
    REST = "rest"
    BOSS = "boss"


class MapNode:
    """Represents a single node in the map"""
    
    def __init__(self, node_id: int, node_type: NodeType, layer: int):
        """
        Initialize a map node
        node_id: unique identifier
        node_type: type of node (battle/treasure/event/rest/boss)
        layer: which layer this node is on (0 = start, max = boss)
        """
        self.id = node_id
        self.type = node_type
        self.layer = layer
        self.children: List[MapNode] = []
        self.parents: List[MapNode] = []
        self.visited = False
        self.available = False
        
        # Visual position (will be calculated during rendering)
        self.x = 0
        self.y = 0
    
    def add_child(self, child: 'MapNode'):
        """Add a child node"""
        if child not in self.children:
            self.children.append(child)
            child.parents.append(self)
    
    def __repr__(self):
        return f"MapNode(id={self.id}, type={self.type.value}, layer={self.layer})"


class MapGenerator:
    """Generates branching map structures"""
    
    def __init__(self, layers: int = 8, branching_factor: float = 2.5):
        """
        Initialize map generator
        layers: number of layers (depth) in the map
        branching_factor: average number of children per node
        """
        self.layers = layers
        self.branching_factor = branching_factor
        self.node_counter = 0
        self.nodes: List[MapNode] = []
        self.layers_dict: Dict[int, List[MapNode]] = {}
    
    def generate(self) -> MapNode:
        """Generate a complete map and return the root node"""
        self.node_counter = 0
        self.nodes = []
        self.layers_dict = {}
        
        # Create start node
        start_node = self._create_node(NodeType.BATTLE, 0)
        self.nodes.append(start_node)
        self.layers_dict[0] = [start_node]
        
        # Generate middle layers
        for layer in range(1, self.layers - 1):
            self._generate_layer(layer)
        
        # Generate boss layer (final layer)
        boss_layer = self.layers - 1
        boss_node = self._create_node(NodeType.BOSS, boss_layer)
        self.nodes.append(boss_node)
        self.layers_dict[boss_layer] = [boss_node]
        
        # Connect previous layer to boss
        prev_layer = self.layers_dict[boss_layer - 1]
        for node in prev_layer:
            node.add_child(boss_node)
        
        return start_node
    
    def _generate_layer(self, layer: int):
        """Generate nodes for a specific layer"""
        prev_layer = self.layers_dict[layer - 1]
        
        # Determine number of nodes in this layer
        # Slightly increase nodes as we go deeper (more branches)
        base_nodes = len(prev_layer)
        num_nodes = random.randint(
            max(2, int(base_nodes * 0.8)),
            int(base_nodes * self.branching_factor) + 1
        )
        num_nodes = min(num_nodes, 6)  # Cap at 6 nodes per layer
        
        # Create nodes
        current_layer = []
        for _ in range(num_nodes):
            node_type = self._random_node_type(layer)
            node = self._create_node(node_type, layer)
            self.nodes.append(node)
            current_layer.append(node)
        
        self.layers_dict[layer] = current_layer
        
        # Connect nodes from previous layer
        self._connect_layers(prev_layer, current_layer)
    
    def _connect_layers(self, prev_layer: List[MapNode], current_layer: List[MapNode]):
        """Connect nodes between two layers"""
        # Ensure each node in current layer has at least one parent
        available_parents = prev_layer.copy()
        
        for node in current_layer:
            # Pick 1-2 parents randomly
            num_parents = random.randint(1, min(2, len(available_parents)))
            parents = random.sample(available_parents, num_parents)
            
            for parent in parents:
                parent.add_child(node)
        
        # Ensure each parent has at least one child
        for parent in prev_layer:
            if not parent.children:
                # Connect to random node in current layer
                child = random.choice(current_layer)
                parent.add_child(child)
    
    def _random_node_type(self, layer: int) -> NodeType:
        """Generate a random node type based on layer"""
        # Weight probabilities based on layer
        if layer <= 2:
            # Early layers: mostly battles
            weights = [0.7, 0.15, 0.10, 0.05]  # battle, treasure, event, rest
        elif layer <= 5:
            # Mid layers: more variety
            weights = [0.5, 0.25, 0.15, 0.10]
        else:
            # Late layers: tougher battles
            weights = [0.6, 0.20, 0.10, 0.10]
        
        types = [NodeType.BATTLE, NodeType.TREASURE, NodeType.EVENT, NodeType.REST]
        return random.choices(types, weights=weights)[0]
    
    def _create_node(self, node_type: NodeType, layer: int) -> MapNode:
        """Create a new node with unique ID"""
        node = MapNode(self.node_counter, node_type, layer)
        self.node_counter += 1
        return node
    
    def get_available_nodes(self) -> List[MapNode]:
        """Get all nodes that are currently available to select"""
        return [node for node in self.nodes if node.available]
    
    def mark_node_visited(self, node: MapNode):
        """Mark a node as visited and update available nodes"""
        node.visited = True
        node.available = False
        
        # Make children available
        for child in node.children:
            if not child.visited:
                child.available = True
