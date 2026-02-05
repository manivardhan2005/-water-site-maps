import json
import sys
import os
from anytree import Node, RenderTree
from anytree.exporter import JsonExporter

def build_tree(json_file_path):
    print(f"Processing {json_file_path}...")
    # Read JSON lines
    urls = {}
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    item = json.loads(line)
                    url = item.get('url')
                    if url:
                        urls[url] = item
                except json.JSONDecodeError:
                    continue
    except FileNotFoundError:
        print(f"File not found: {json_file_path}")
        return

    # Build Tree
    nodes = {}
    
    # Create all nodes
    for url, data in urls.items():
        title = data.get('title', '')
        # Clean title
        if ' |' in title:
            title = title.split(' |')[0]
        nodes[url] = Node(url, url=url, title=title)

    # Link parents
    roots = []
    for url, data in urls.items():
        parent_url = data.get('parent_url')
        # Prevent self-loops and ensure parent exists
        if parent_url and parent_url != url and parent_url in nodes:
            try:
                nodes[url].parent = nodes[parent_url]
            except Exception:
                # Fallback for cycles or other tree errors
                roots.append(nodes[url])
        else:
            # If parent not found or empty or self-loop, it's a root
            roots.append(nodes[url])

    # Convert to JSON for HTML
    exporter = JsonExporter(indent=2, sort_keys=True)
    tree_data = []

    # Only process legitimate roots (often just one or few for the main site)
    # We might have many loose subsets if crawling was partial.
    # We will group them.

    for root in roots:
        tree_data.append(json.loads(exporter.export(root)))

    base_name = os.path.splitext(os.path.basename(json_file_path))[0]
    
    # HTML Template with D3.js v7
    html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Tree Visualization: {base_name}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            padding: 20px;
            background-color: #f4f6f8;
        }}
        .node circle {{
            fill: #999;
            stroke: steelblue;
            stroke-width: 1.5px;
            cursor: pointer;
        }}
        .node text {{
            font: 12px sans-serif;
        }}
        .link {{
            fill: none;
            stroke: #ccc;
            stroke-width: 1.5px;
        }}
        .node--internal circle {{
            fill: #555;
        }}
        .node--internal text {{
            text-shadow: 0 1px 0 #fff, 0 -1px 0 #fff, 1px 0 0 #fff, -1px 0 0 #fff;
        }}
    </style>
</head>
<body>
    <h1>Site Structure: {base_name}</h1>
    <p>Click nodes to expand/collapse. Zoom and pan enabled.</p>
    <div id="tree-container"></div>
    
    <script src="https://d3js.org/d3.v7.min.js"></script>
    <script>
        const treeData = {json.dumps(tree_data)};
        
        // If we have multiple roots, pick the largest one or create a dummy root
        let rootData;
        if (treeData.length > 1) {{
            // Find the likely real root (usually the shortest URL or the one matching the domain)
            // For now, let's just create a super-root if needed, or just allow the user to see the first big one.
            // Let's create a synthetic root.
            rootData = {{ "name": "ROOT", "title": "All Roots", "children": treeData }};
        }} else if (treeData.length === 1) {{
            rootData = treeData[0];
        }} else {{
            document.body.innerHTML += "<p>No data found.</p>";
            throw new Error("No data");
        }}

        const width = window.innerWidth - 40;
        const height = window.innerHeight - 100;

        const svg = d3.select("#tree-container").append("svg")
            .attr("width", width)
            .attr("height", height)
            .call(d3.zoom().on("zoom", (event) => {{
                g.attr("transform", event.transform);
            }}))
            .append("g")
            .attr("transform", "translate(100,0)"); // Start with some padding

        const g = svg.append("g");

        let i = 0,
            duration = 750,
            root;

        // Declares a tree layout and assigns the size
        const treeMap = d3.tree().nodeSize([25, 200]); # Height, Width spacing

        // Assigns parent, children, height, depth
        root = d3.hierarchy(rootData, function(d) {{ return d.children; }});
        root.x0 = height / 2;
        root.y0 = 0;

        // Collapse after the second level
        if (root.children) {{
            root.children.forEach(collapse);
        }}

        update(root);

        function collapse(d) {{
            if(d.children) {{
                d._children = d.children;
                d._children.forEach(collapse);
                d.children = null;
            }}
        }}

        function update(source) {{

            // Assigns the x and y position for the nodes
            const treeData = treeMap(root);

            // Compute the new tree layout
            const nodes = treeData.descendants(),
                links = treeData.links();

            // Normalize for fixed-depth
            nodes.forEach(function(d){{ d.y = d.depth * 250 }});

            // ****************** Nodes section ******************

            // Update the nodes...
            const node = g.selectAll('g.node')
                .data(nodes, function(d) {{return d.id || (d.id = ++i); }});

            // Enter any new modes at the parent's previous position.
            const nodeEnter = node.enter().append('g')
                .attr('class', 'node')
                .attr("transform", function(d) {{
                    return "translate(" + source.y0 + "," + source.x0 + ")";
                }})
                .on('click', click);

            // Add Circle for the nodes
            nodeEnter.append('circle')
                .attr('class', 'node')
                .attr('r', 1e-6)
                .style("fill", function(d) {{
                    return d._children ? "lightsteelblue" : "#fff";
                }});

            // Add labels for the nodes
            nodeEnter.append('text')
                .attr("dy", ".35em")
                .attr("x", function(d) {{
                    return d.children || d._children ? -13 : 13;
                }})
                .attr("text-anchor", function(d) {{
                    return d.children || d._children ? "end" : "start";
                }})
                .text(function(d) {{ return d.data.title || d.data.name; }});
            
            // Tooltip for URL
            nodeEnter.append('title').text(d => d.data.name);

            // UPDATE
            const nodeUpdate = node.merge(nodeEnter);

            // Transition to the proper position for the node
            nodeUpdate.transition()
                .duration(duration)
                .attr("transform", function(d) {{ 
                    return "translate(" + d.y + "," + d.x + ")";
                }});

            // Update the node attributes and style
            nodeUpdate.select('circle.node')
                .attr('r', 6)
                .style("fill", function(d) {{
                    return d._children ? "lightsteelblue" : "#fff";
                }})
                .attr('cursor', 'pointer');


            // Remove any exiting nodes
            const nodeExit = node.exit().transition()
                .duration(duration)
                .attr("transform", function(d) {{
                    return "translate(" + source.y + "," + source.x + ")";
                }})
                .remove();

            nodeExit.select('circle')
                .attr('r', 1e-6);

            nodeExit.select('text')
                .style('fill-opacity', 1e-6);

            // ****************** links section ******************

            // Update the links...
            const link = g.selectAll('path.link')
                .data(links, function(d) {{ return d.id; }});

            // Enter any new links at the parent's previous position.
            const linkEnter = link.enter().insert('path', "g")
                .attr("class", "link")
                .attr('d', function(d){{
                    const o = {{x: source.x0, y: source.y0}}
                    return diagonal(o, o)
                }});

            // UPDATE
            const linkUpdate = link.merge(linkEnter);

            // Transition back to the parent element position
            linkUpdate.transition()
                .duration(duration)
                .attr('d', function(d){{ return diagonal(d, d.parent) }});

            // Remove any exiting links
            const linkExit = link.exit().transition()
                .duration(duration)
                .attr('d', function(d) {{
                    const o = {{x: source.x, y: source.y}}
                    return diagonal(o, o)
                }})
                .remove();

            // Store the old positions for transition.
            nodes.forEach(function(d){{
                d.x0 = d.x;
                d.y0 = d.y;
            }});

            // Creates a curved (diagonal) path from parent to the child nodes
            function diagonal(s, d) {{

                path = `M ${{s.y}} ${{s.x}}
                        C ${{ (s.y + d.y) / 2 }} ${{s.x}},
                          ${{ (s.y + d.y) / 2 }} ${{d.x}},
                          ${{d.y}} ${{d.x}}`

                return path
            }}

            // Toggle children on click.
            function click(event, d) {{
                if (d.children) {{
                    d._children = d.children;
                    d.children = null;
                }} else {{
                    d.children = d._children;
                    d._children = null;
                }}
                update(d);
            }}
        }}

    </script>
</body>
</html>
    """

    output_path = f"{base_name}_tree_interactive.html"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"Saved interactive HTML tree to {output_path}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        build_tree(sys.argv[1])
    else:
        print("Usage: python visualize_tree.py <scrapy_output.jsonl>")
