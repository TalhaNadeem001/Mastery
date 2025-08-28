import { useEffect, useState } from "react";
import { Input } from "@/components/ui/input";
import { useNavigate } from "react-router-dom";
import axios from "axios";

function App() {
  const [query, setQuery] = useState("");       // What user types
  const navigate = useNavigate();

  const handleKeyDown = async (e) => {
    if (e.key === "Enter") {
      try {
        const res = await axios.get("http://127.0.0.1:8000/study-plans", {
          params: { query } // send topic as query param
        });
        navigate("/study", { state: { topic: res.data.topic, skillTree: res.data.skill_tree } });
      } catch (err) {
        console.error(err);
      }
    }
  };

  return (
    <div className="w-screen h-screen flex flex-col justify-center items-center bg-gradient-to-b from-gray-100 to-gray-300 px-4">
      <h1 className="font-sans text-6xl md:text-7xl font-extrabold text-gray-900 mb-6 text-center drop-shadow-sm">
        Welcome to Mastery
      </h1>
      <p className="text-gray-700 text-lg mb-8 text-center max-w-xl">
        Pick a topic and start your journey to mastery.
      </p>
      <Input
        className="w-full max-w-md px-6 py-4 text-lg rounded-3xl bg-white text-gray-900 font-semibold shadow-md border-2 border-gray-200 focus:border-gray-500 focus:ring-2 focus:ring-gray-400 focus:outline-none transition-all duration-200"
        placeholder="Enter your topic"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        onKeyDown={handleKeyDown}
      />
    </div>
  );
}

export default App;