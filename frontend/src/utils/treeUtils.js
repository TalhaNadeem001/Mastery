import * as d3 from "d3";

export const buildHierarchy = (tree) => {
  const nodes = [];
  tree.levels.forEach((level) => {
    level.skills.forEach((skill) => nodes.push({ ...skill, level: level.level }));
  });

  // Create map of nodes with children initialized
  const idMap = new Map(nodes.map((n) => [n.id, { ...n, children: [] }]));

  // Root node for the entire tree
  const root = { id: "ROOT", name: "Mastery Root", children: [] };

  nodes.forEach((node) => {
    if (!node.parent_node) {
      // No parent, so attach to root
      root.children.push(idMap.get(node.id));
    } else {
      const parent = idMap.get(node.parent_node);
      if (parent) {
        parent.children.push(idMap.get(node.id));
      } else {
        // If parent isn't found, attach to root as fallback
        root.children.push(idMap.get(node.id));
      }
    }
  });

  return root;
};

export const layoutNodes = (root, skillTree, LEVEL_SPACING) => {
  const levelCount = skillTree.levels.length;
  const maxRadius = levelCount * LEVEL_SPACING;
  const width = maxRadius * 2 * 1.5;
  const height = maxRadius * 2 * 1.5;
  const centerX = width / 2;
  const centerY = height / 2;

  // Use a Set to track already added node IDs
  const seen = new Set();

  const pruneDuplicates = (node) => {
    if (!node.children) return null;

    node.children = node.children.filter((child) => {
      if (seen.has(child.id)) return false;
      seen.add(child.id);
      return true;
    });

    node.children.forEach(pruneDuplicates);
    return node;
  };

  pruneDuplicates(root);

  const rootNode = d3.hierarchy(root, (d) => d.children);
  const treeLayout = d3.cluster().size([2 * Math.PI, maxRadius]);
  treeLayout(rootNode);

  rootNode.descendants().forEach((d) => {
    d.xPos = centerX + d.y * Math.cos(d.x - Math.PI / 2);
    d.yPos = centerY + d.y * Math.sin(d.x - Math.PI / 2);
  });

  // instead of setting state, return the values
  return {
    dimensions: { width, height },
    nodes: rootNode.descendants(),
    links: rootNode.links(),
  };
};
