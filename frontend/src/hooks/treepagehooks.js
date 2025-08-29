import { useEffect } from "react";
import { buildHierarchy, layoutNodes } from "../utils/treeUtils";
import * as d3 from "d3";
import axios from "axios";

export function useTreeLayout(skillTree, LEVEL_SPACING, setDimensions, setAllNodes, setLinks) {
  useEffect(() => {
    if (!skillTree || !skillTree.levels) return;
    const root = buildHierarchy(skillTree);
    const { dimensions, nodes, links } = layoutNodes(root, skillTree, LEVEL_SPACING);

    setDimensions(dimensions);
    setAllNodes(nodes);
    setLinks(links);
  }, [skillTree, LEVEL_SPACING, setDimensions, setAllNodes, setLinks]);
}

export function useSvgRender(svgRef, allNodes, links, dimensions, completedNodes, setSelectedNode, setGenNode, setCoordinates) {
  useEffect(() => {
    if (!allNodes.length) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();
    svg.attr("width", dimensions.width).attr("height", dimensions.height);

    // --- Links ---
    svg
      .selectAll("path")
      .data(links)
      .enter()
      .append("path")
      .attr("d", d3.linkRadial().angle(d => d.x).radius(d => d.y))
      .attr("transform", `translate(${dimensions.width / 2}, ${dimensions.height / 2})`)
      .attr("stroke", d => (completedNodes.has(d.target.data.id) ? "#f4d03f" : "#999"))
      .attr("fill", "none")
      .attr("stroke-width", 2)
      .attr("stroke-opacity", 0.7)
      .style("filter", d =>
        completedNodes.has(d.target.data.id) ? "drop-shadow(0px 0px 6px yellow)" : "none"
      );

    // --- Nodes ---
    const nodeElements = svg
      .selectAll("circle")
      .data(allNodes)
      .enter()
      .append("circle")
      .attr("cx", d => d.xPos)
      .attr("cy", d => d.yPos)
      .attr("r", d => (d.data.id === "ROOT" ? 32 : 20)) // ROOT_RADIUS/NODE_RADIUS could be passed in
      .attr("fill", d =>
        d.data.id === "ROOT"
          ? "#e63946"
          : completedNodes.has(d.data.id)
          ? "#f4d03f"
          : "#ccc"
      )
      .attr("stroke", "#fff")
      .attr("stroke-width", 2)
      .style("cursor", "pointer")
      .on("click", (event, d) => {
        setSelectedNode({ ...d.data });
        setGenNode({...d.data});
        setCoordinates({x: d.xPos, y: d.yPos})
      });

    nodeElements
      .on("mouseenter", function () {
        d3.select(this).transition().duration(150).attr("r", 28).attr("stroke-width", 3);
      })
      .on("mouseleave", function () {
        const d = d3.select(this).datum();
        d3.select(this)
          .transition()
          .duration(150)
          .attr("r", d.data.id === "ROOT" ? 32 : 20)
          .attr("stroke-width", 2);
      });

    // --- Labels ---
    svg
      .selectAll("text")
      .data(allNodes)
      .enter()
      .append("text")
      .attr("x", d => d.xPos)
      .attr("y", d => d.yPos - 25)
      .attr("text-anchor", "middle")
      .attr("font-size", "12px")
      .text(d => d.data.name);
  }, [allNodes, links, dimensions, completedNodes, setSelectedNode]);
}

export function useFetchNodeDetails(
  selectedNode,
  skillTree,
  setSelectedNode,
  svgRef,
  allNodes,
  setGenNode
) {

    useEffect(() => {
        if (!selectedNode) return;

        if (
        selectedNode.overview !== undefined &&
        selectedNode.checklist !== undefined &&
        selectedNode.resources !== undefined
        )
        return;

        const fetchNodeDetails = async () => {
        try {
            const payload = { node: selectedNode, topic: skillTree.topic };
            const response = await axios.post(
            "http://127.0.0.1:8000/api/nodes/generate",
            payload
            );

            const updatedNodeData = {
            ...selectedNode,
            ...response.data.node_data
            };

            // update genNode state safely
            setGenNode({...updatedNodeData});

            // update the corresponding D3 circle
            if (svgRef.current) {
            const svg = d3.select(svgRef.current);
            svg
                .selectAll("circle")
                .filter(d => d.data.id === selectedNode.id)
                .datum(updatedNodeData)
                .attr("fill", "#4caf50");
            }

        } catch (err) {
            console.error("Error fetching node details:", err);
        }
        };

        fetchNodeDetails();
    }, [selectedNode, skillTree.topic, svgRef, allNodes, setGenNode]);
  
}

export function useClickOutside(ref, callback) {
  useEffect(() => {
    function handleClickOutside(event) {
      if (ref.current && !ref.current.contains(event.target)) {
        callback(); // run your function when clicking outside
      }
    }

    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [ref, callback]);
}
