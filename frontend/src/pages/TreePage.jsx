import { useEffect, useState } from "react";
import axios from "axios";
import { TransformWrapper, TransformComponent } from "react-zoom-pan-pinch";
import RadialSkillTree from "../components/RadialSkillTree";

function TreePage() {
  const [skillTree, setSkillTree] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await axios.get("http://127.0.0.1:8000/get-plan");
        setSkillTree(response.data || null);
      } catch (err) {
        console.error(err);
      }
    };
    fetchData();
  }, []);

  if (!skillTree) return <div>Loading...</div>;

  return (
    <div className="w-full h-screen bg-gray-50 overflow-hidden relative">
      {/* Header */}
      <h1 className="absolute top-6 left-0 w-full text-center z-50 text-4xl font-extrabold text-gray-900">
        {skillTree.topic || "Skill Tree"}
      </h1>

      {/* Zoom & Pan */}
      <TransformWrapper
        initialScale={0.7}
        minScale={0.2}
        centerOnInit={false}
        maxScale={3}
        wheel={{ step: 0.1, limitsOnWheel: false, }}
        doubleClick={{ disabled: true }}
        options={{
          limitToBounds: false, // disables the automatic snapping back to bounds
          centerZoomedOut: false,
        }}
        pan={{ velocity: false }}
        pinch={{ velocity: false }}
      >
        <TransformComponent>
          <div className="w-[2000px] h-screen flex justify-center items-center">
            <RadialSkillTree skillTree={skillTree} />
          </div>
        </TransformComponent>
      </TransformWrapper>
    </div>
  );
}

export default TreePage;
