"""
Test script for map generation
Generate and display multiple maps to verify structure
"""

from game.map.map_generator import MapGenerator, NodeType


def print_map_structure(generator: MapGenerator):
    """Print the structure of a generated map"""
    print("\n" + "="*60)
    print(f"Map Structure: {generator.layers} layers, {len(generator.nodes)} total nodes")
    print("="*60)
    
    for layer_idx in range(generator.layers):
        if layer_idx in generator.layers_dict:
            nodes = generator.layers_dict[layer_idx]
            print(f"\nLayer {layer_idx}: {len(nodes)} nodes")
            
            for node in nodes:
                type_symbol = {
                    NodeType.BATTLE: "⚔️ ",
                    NodeType.TREASURE: "💰",
                    NodeType.EVENT: "❓",
                    NodeType.REST: "🛌",
                    NodeType.BOSS: "👹",
                }
                
                symbol = type_symbol.get(node.type, "?")
                children_count = len(node.children)
                parents_count = len(node.parents)
                
                print(f"  {symbol} Node {node.id:2d} ({node.type.value:8s}) - "
                      f"Parents: {parents_count}, Children: {children_count}")


def test_map_generation(num_maps: int = 10):
    """Generate multiple maps and display statistics"""
    print("\n" + "#"*60)
    print(f"# Testing Map Generation: {num_maps} maps")
    print("#"*60)
    
    for i in range(num_maps):
        print(f"\n\n{'='*60}")
        print(f"MAP #{i+1}")
        print('='*60)
        
        # Generate map
        generator = MapGenerator(layers=8, branching_factor=2.5)
        root = generator.generate()
        
        # Print structure
        print_map_structure(generator)
        
        # Verify connectivity
        verify_connectivity(generator)
        
        # Count node types
        count_node_types(generator)


def verify_connectivity(generator: MapGenerator):
    """Verify that all nodes are connected properly"""
    print("\n--- Connectivity Check ---")
    
    issues = []
    
    # Check that all nodes (except root) have parents
    for node in generator.nodes:
        if node.layer == 0:  # Root node
            if len(node.parents) > 0:
                issues.append(f"Root node {node.id} has parents!")
        else:  # Non-root nodes
            if len(node.parents) == 0:
                issues.append(f"Node {node.id} at layer {node.layer} has no parents!")
    
    # Check that all nodes (except boss) have children
    for node in generator.nodes:
        if node.layer == generator.layers - 1:  # Boss layer
            if len(node.children) > 0:
                issues.append(f"Boss node {node.id} has children!")
        elif node.layer < generator.layers - 1:  # Non-boss nodes
            if len(node.children) == 0:
                issues.append(f"Node {node.id} at layer {node.layer} has no children!")
    
    if issues:
        print("❌ Issues found:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("✅ All nodes properly connected!")


def count_node_types(generator: MapGenerator):
    """Count and display distribution of node types"""
    print("\n--- Node Type Distribution ---")
    
    type_counts = {}
    for node in generator.nodes:
        node_type = node.type
        type_counts[node_type] = type_counts.get(node_type, 0) + 1
    
    total = len(generator.nodes)
    for node_type, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total) * 100
        print(f"  {node_type.value:8s}: {count:2d} nodes ({percentage:5.1f}%)")


if __name__ == "__main__":
    test_map_generation(10)
    
    print("\n\n" + "#"*60)
    print("# Map Generation Test Complete!")
    print("#"*60)
