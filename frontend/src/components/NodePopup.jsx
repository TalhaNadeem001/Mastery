export function NodePopup({
  popupRef,
  selectedNode,
  completedNodes,
  toggleCompleted,
  setSelectedNode,
  genNode
}) {

    console.log("inner: ", genNode);
  return (
    <div
      ref={popupRef}
      className="absolute top-1/2 left-1/2 w-4/5 max-w-5xl max-h-[90vh] overflow-y-auto p-8 space-y-6 font-sans text-gray-800 bg-white rounded-2xl shadow-2xl transform -translate-x-1/2 -translate-y-1/2 z-50 scale-100 transition-all duration-200"
    >
      {/* Completed Checkbox */}
      <div className="flex items-center mb-4">
        <input
          type="checkbox"
          id="completed-node"
          checked={completedNodes.has(genNode.id)}
          onChange={() => toggleCompleted(genNode.id)}
          className="mr-2 w-5 h-5 text-blue-600 rounded border-gray-300 cursor-pointer"
        />
        <label
          htmlFor="completed-node"
          className="cursor-pointer font-semibold text-gray-900"
        >
          Mark as Completed
        </label>
      </div>

      {/* Overview Section */}
      {genNode.overview && (
        <div className="bg-gray-50 p-4 rounded-lg shadow-sm">
          <h3 className="text-lg font-semibold mb-2 text-gray-900">Overview</h3>
          <p>{genNode.overview}</p>
        </div>
      )}

      {/* Checklist Section */}
      {genNode.checklist?.length > 0 && (
        <div className="bg-gray-50 p-4 rounded-lg shadow-sm">
          <h3 className="text-lg font-semibold mb-2 text-gray-900">Checklist</h3>
          <ul className="space-y-2">
            {genNode.checklist.map((item, idx) => (
              <li key={idx} className="flex items-center">
                <input
                  type="checkbox"
                  id={`check-${idx}`}
                  className="mr-2 w-4 h-4 text-blue-600 rounded border-gray-300"
                />
                <label htmlFor={`check-${idx}`} className="cursor-pointer">
                  {item}
                </label>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Resources Section */}
      {genNode.resources?.length > 0 && (
        <div className="bg-gray-50 p-4 rounded-lg shadow-sm">
          <h3 className="text-lg font-semibold mb-2 text-gray-900">Resources</h3>
          <ul className="space-y-2">
            {genNode.resources.map((res, idx) => (
              <li key={idx} className="border border-gray-200 rounded-lg">
                <button
                  className="w-full text-left px-4 py-2 font-semibold text-gray-800 hover:bg-gray-100 flex justify-between items-center focus:outline-none"
                  onClick={() =>
                    setSelectedNode((prev) => {
                      const expanded = prev.expandedSteps || {};
                      return {
                        ...prev,
                        expandedSteps: {
                          ...expanded,
                          [idx]: !expanded[idx],
                        },
                      };
                    })
                  }
                >
                  <span>{res.step}</span>
                  <span className="ml-2">
                    {genNode.expandedSteps?.[idx] ? "▲" : "▼"}
                  </span>
                </button>

                {genNode.expandedSteps?.[idx] && (
                  <ul className="pl-6 py-2 space-y-1">
                    {res.resources?.map((link, linkIdx) => (
                      <li key={linkIdx}>
                        <a
                          href={link.link}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-blue-600 hover:underline"
                        >
                          {link.name}
                        </a>
                      </li>
                    ))}
                  </ul>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
