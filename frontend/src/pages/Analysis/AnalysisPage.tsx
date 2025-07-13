// ✅ Extended version of your AnalysisPage with improvements:
// - Added: User Query panel
// - Added: Step-by-step workflow expander
// - Added: Legend and Download section
// - Clean, same structure

import Aurora from "@/customComponents/Aurora"
import Navbar from "@/customComponents/Navbar/Navbar"
import { Circle, Download } from "lucide-react"
import Map from "@/customComponents/Map/Map"
import { useState } from "react"

const AnalysisPage = () => {
  const steps = [
    {
      title: "Identified Geographical Area",
      description: "Kerala"
    },
    {
      title: "Determined Analysis Type",
      description: "Flood Risk Assessment"
    },
    {
      title: "Searched Relevant Datasets",
      description: "Elevation Models, Rainfall Data, Historical Flood Records"
    },
    {
      title: "Formulated Workflow",
      description: "Integrated Datasets to Generate Flood Risk Map"
    }
  ]

  const detailedSteps = [
    "Load elevation model of Kerala",
    "Overlay rainfall data from IMD",
    "Perform hydrological analysis",
    "Generate flood risk zones based on thresholds"
  ]

  const [showWorkflow, setShowWorkflow] = useState(false)

  return (
    <>
      <Aurora
        colorStops={["#3A29FF", "#FF94B4", "#FF3232"]}
        blend={0.5}
        amplitude={0.3}
        speed={2}
      />
      <Navbar />

      <div className="w-[95%] md:w-4/5 mx-auto mt-6 text-white">
        <h1 className="text-5xl font-bold">Flood Prone Regions in Kerala</h1>

        {/* User Query display */}
        <div className="mt-4 text-base text-gray-300">
          <span className="font-semibold text-white">User Query:</span> "Show flood-prone areas in Kerala based on rainfall and elevation"
        </div>

        <h2 className="text-3xl font-normal mt-6">Chain of Thought (CoT)</h2>

        <div className="space-y-2.5 mt-4">
          {steps.map((step, idx) => (
            <div key={idx} className="flex">
              <div className="flex flex-col items-center mr-3">
                <Circle fill="white" size={16} />
                {idx !== steps.length - 1 && (
                  <div className="h-10 bg-white w-0.5 mt-0.5"></div>
                )}
              </div>
              <div className="text-lg">
                <p className="font-semibold">{step.title}</p>
                <p className="text-orange-300">{step.description}</p>
              </div>
            </div>
          ))}
        </div>

        {/* Expandable workflow plan */}
        <div className="mt-6">
          <button
            className="text-sm text-blue-400 underline"
            onClick={() => setShowWorkflow(!showWorkflow)}
          >
            {showWorkflow ? "Hide LLM-Generated Workflow" : "View LLM-Generated Workflow"}
          </button>
          {showWorkflow && (
            <ul className="mt-2 ml-4 list-disc text-gray-300">
              {detailedSteps.map((step, idx) => (
                <li key={idx}>{step}</li>
              ))}
            </ul>
          )}
        </div>

        {/* Summary */}
        <div className="mt-10">
          <h2 className="text-2xl font-semibold">Workflow Summary</h2>
          <p className="mt-2 text-gray-300 leading-relaxed text-base">
            The workflow integrates elevation data to identify low-lying areas,
            rainfall data to assess precipitation patterns, and historical flood
            records to understand past flood events. These datasets are processed
            using geospatial techniques like spatial interpolation, overlay
            analysis, and hydrological modeling to delineate flood-prone regions.
            The resulting flood risk map categorizes areas based on their
            susceptibility to flooding.
          </p>
        </div>
      </div>

      <Map />

      {/* Download & legend section */}
      <div className="w-[95%] md:w-4/5 mx-auto mt-6 text-white">
        <div className="flex flex-wrap items-center justify-between mt-4">
          <div className="text-sm text-gray-400">
            <p className="font-semibold">Legend:</p>
            <p>🔵 Low Risk &nbsp;&nbsp;&nbsp; 🟡 Medium Risk &nbsp;&nbsp;&nbsp; 🔴 High Risk</p>
          </div>
          <div className="space-x-4">
            <button className="flex items-center text-sm text-green-400 hover:underline">
              <Download className="mr-1 w-4 h-4" /> GeoJSON
            </button>
            <button className="flex items-center text-sm text-blue-400 hover:underline">
              <Download className="mr-1 w-4 h-4" /> Workflow JSON
            </button>
          </div>
        </div>
      </div>

      {/* Analysis Metrics */}
      <div className="w-[95%] md:w-4/5 mx-auto mt-12 mb-8">
        <h2 className="text-3xl font-bold text-white mb-8">Analysis Metrics</h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Performance Metrics */}
          <div className="backdrop-blur-md bg-white/10 border border-white/20 rounded-xl p-6 shadow-lg">
            <h3 className="text-xl font-semibold text-white mb-4 flex items-center">
              <Circle className="w-5 h-5 mr-2 text-green-400" fill="currentColor" />
              Performance Metrics
            </h3>
            <div className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-gray-300">Accuracy:</span>
                <div className="flex items-center">
                  <div className="w-24 h-2 bg-gray-700 rounded-full mr-3">
                    <div className="w-[85%] h-full bg-green-500 rounded-full"></div>
                  </div>
                  <span className="text-white font-semibold">85%</span>
                </div>
              </div>

              <div className="flex justify-between items-center">
                <span className="text-gray-300">Precision:</span>
                <div className="flex items-center">
                  <div className="w-24 h-2 bg-gray-700 rounded-full mr-3">
                    <div className="w-[80%] h-full bg-blue-500 rounded-full"></div>
                  </div>
                  <span className="text-white font-semibold">80%</span>
                </div>
              </div>

              <div className="flex justify-between items-center">
                <span className="text-gray-300">Recall:</span>
                <div className="flex items-center">
                  <div className="w-24 h-2 bg-gray-700 rounded-full mr-3">
                    <div className="w-[75%] h-full bg-yellow-500 rounded-full"></div>
                  </div>
                  <span className="text-white font-semibold">75%</span>
                </div>
              </div>

              <div className="flex justify-between items-center">
                <span className="text-gray-300">F1 Score:</span>
                <div className="flex items-center">
                  <div className="w-24 h-2 bg-gray-700 rounded-full mr-3">
                    <div className="w-[77%] h-full bg-purple-500 rounded-full"></div>
                  </div>
                  <span className="text-white font-semibold">77%</span>
                </div>
              </div>
            </div>
          </div>

          {/* Processing Info */}
          <div className="backdrop-blur-md bg-white/10 border border-white/20 rounded-xl p-6 shadow-lg">
            <h3 className="text-xl font-semibold text-white mb-4 flex items-center">
              <Circle className="w-5 h-5 mr-2 text-blue-400" fill="currentColor" />
              Processing Information
            </h3>
            <div className="space-y-4">
              <div>
                <span className="text-gray-300 text-sm font-medium">Processing Time:</span>
                <p className="text-white text-lg font-semibold">20 secs</p>
              </div>

              <div>
                <span className="text-gray-300 text-sm font-medium">Data Sources:</span>
                <div className="mt-2 space-y-1">
                  <div className="flex items-center text-white">
                    <div className="w-2 h-2 bg-green-400 rounded-full mr-2"></div>
                    <span className="text-sm">NASA SRTM</span>
                  </div>
                  <div className="flex items-center text-white">
                    <div className="w-2 h-2 bg-blue-400 rounded-full mr-2"></div>
                    <span className="text-sm">IMD Rainfall Data</span>
                  </div>
                  <div className="flex items-center text-white">
                    <div className="w-2 h-2 bg-purple-400 rounded-full mr-2"></div>
                    <span className="text-sm">Kerala Disaster Management Authority</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  )
}

export default AnalysisPage
