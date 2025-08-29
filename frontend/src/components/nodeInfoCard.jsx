import {
  Card,
  CardAction,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { useRef } from "react";
import { useClickOutside } from "../hooks/treepagehooks";


function NodeInfoCard({ coords, onClose, data }) {
  const cardRef = useRef(null);

  useClickOutside(cardRef, onClose);

  return (
    <Card
    ref={cardRef}
    className="absolute z-50 w-200 border border-gray-200 rounded-xl shadow-lg bg-white"
    style={{
        left: coords.x,
        top: coords.y,
    }}
    >
        <CardHeader className="pb-2 border-b border-gray-200">
            <CardTitle className="text-lg font-bold text-indigo-600">
            {data?.name || "No Name"}
            </CardTitle>
            <CardDescription className="text-sm text-gray-600 mt-1">
            {data?.overview || "No overview available."}
            </CardDescription>
        </CardHeader>

        <CardContent className="mt-3 space-y-4">
            {/* Category & Difficulty */}
            <div className="flex justify-between text-sm text-gray-500">
            <span className="font-medium">Category: {data?.category || "-"}</span>
            <span className="font-medium">
                Difficulty: {Array(data?.difficulty || 0).fill("★").join("")}
            </span>
            </div>

            {/* Checklist */}
            {data?.checklist?.length > 0 && (
            <div>
                <h4 className="text-gray-700 font-semibold mb-1">Checklist:</h4>
                <ul className="list-disc list-inside space-y-1 text-gray-600 text-sm">
                {data.checklist.map((item, idx) => (
                    <li key={idx}>{item}</li>
                ))}
                </ul>
            </div>
            )}
        </CardContent>

        <CardFooter className="mt-3 border-t border-gray-200 flex justify-end">
            <button className="bg-indigo-600 text-white px-4 py-1 rounded-lg hover:bg-indigo-700 transition">
            Completed
            </button>
        </CardFooter>
    </Card>
  );
}

export default NodeInfoCard