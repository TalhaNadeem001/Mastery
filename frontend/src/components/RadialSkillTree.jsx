import { useRef, useState } from "react";
import { useTreeLayout, useSvgRender, useFetchNodeDetails } from "../hooks/treepagehooks";
import { NodePopup } from "./NodePopup";
import NodeInfoCard from "./nodeInfoCard";

const LEVEL_SPACING = 150;

const RadialSkillTree = ({ skillTree }) => {
  
  const svgRef = useRef();
  const [dimensions, setDimensions] = useState({ width: 0, height: 0 });
  const [allNodes, setAllNodes] = useState([]);
  const [links, setLinks] = useState([]);
  const [selectedNode, setSelectedNode] = useState(null);
  const [genNode, setGenNode] = useState(null);
  const [completedNodes, setCompletedNodes] = useState(new Set());
  const [coordinates, setCoordinates] = useState(false);

  useTreeLayout(skillTree, LEVEL_SPACING, setDimensions, setAllNodes, setLinks);
  useSvgRender(svgRef, allNodes, links, dimensions, completedNodes, setSelectedNode, setGenNode, setCoordinates);
  useFetchNodeDetails(selectedNode, skillTree, setSelectedNode, svgRef, allNodes, setGenNode);
  
  const toggleCompleted = (nodeId) => {
    // Map for easy lookup
    const nodeMap = new Map(allNodes.map((n) => [n.data.id, n.data]));
    const node = nodeMap.get(nodeId);
    if (!node) return;

    const prereqs = node.prerequisites || [];

    // Check all prerequisites are completed
    const unmetPrereqs = prereqs.filter((pid) => !completedNodes.has(pid));

    if (unmetPrereqs.length > 0) {
      // Convert IDs to names for the alert
      const unmetNames = unmetPrereqs.map(
        (pid) => nodeMap.get(pid)?.name || pid
      );
      alert(
        `Cannot complete "${node.name}". Complete prerequisites first: ${unmetNames.join(", ")}`
      );
      return;
    }

    // Toggle completion
    setCompletedNodes((prev) => {
      const newSet = new Set(prev);
      if (newSet.has(nodeId)) newSet.delete(nodeId);
      else newSet.add(nodeId);
      return newSet;
    });

    setSelectedNode(null); // close popup
  };

  console.log("outer: ", genNode);

  return (
    <div style={{ position: "relative" }}>
      <svg ref={svgRef}></svg>

      {selectedNode && (
        // <NodePopup
        //   popupRef={popupRef}
        //   selectedNode={selectedNode}
        //   genNode={genNode}
        //   completedNodes={completedNodes}
        //   toggleCompleted={toggleCompleted}
        //   setSelectedNode={setSelectedNode}
        // />
        <NodeInfoCard coords={coordinates} onClose={() => setSelectedNode(null)} data={genNode}/>
      )}
    </div>
  );
};

export default RadialSkillTree;
