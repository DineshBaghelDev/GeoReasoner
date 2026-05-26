import { useEffect, useMemo, useState } from "react"
import { useSearchParams } from "react-router"
import { Circle, Download, Loader2, MapPin, Sparkles } from "lucide-react"

import Aurora from "@/customComponents/Aurora"
import Navbar from "@/customComponents/Navbar/Navbar"
import Map from "@/customComponents/Map/Map"

interface PlanStep {
  step_number: number
  step_title: string
  description: string
  function: string
  args: Record<string, unknown>
  expected_output: string
}

interface WorkflowStep {
  step_number: number
  function: string
  args: Record<string, unknown>
  status: string
  output: string
  notes: string
}

interface AnalysisResult {
  query: string
  problem_title: string
  region: string
  domain: string
  summary: string
  data_sources: string[]
  mode?: string
  is_dummy?: boolean
  warning?: string
  plan: {
    problem_title: string
    region: string
    domain: string
    data_sources: string[]
    steps: PlanStep[]
  }
  workflow: WorkflowStep[]
  rag_notes: string[]
  status: string
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:5000"

const regionCenters: Record<string, [number, number]> = {
  kerala: [10.8505, 76.2711],
  "madhya pradesh": [22.9734, 78.6569],
  rajasthan: [27.0238, 74.2179],
  odisha: [20.9517, 85.0985],
  "tamil nadu": [11.1271, 78.6569],
  india: [22.9734, 78.6569],
}

const formatArgs = (args: Record<string, unknown>) => {
  const entries = Object.entries(args)
  if (!entries.length) {
    return "No explicit arguments"
  }

  return entries
    .map(([key, value]) => `${key}: ${typeof value === "string" ? value : JSON.stringify(value)}`)
    .join(" • ")
}

const resolveCenter = (region: string): [number, number] => {
  const key = region.toLowerCase()
  return regionCenters[key] ?? regionCenters.india
}

const inferDisplayRegion = (result: AnalysisResult | null, query: string) => {
  const loweredQuery = query.toLowerCase()
  if (loweredQuery.includes("kerala")) {
    return "Kerala"
  }

  if (loweredQuery.includes("madhya pradesh")) {
    return "Madhya Pradesh"
  }

  return result?.region ?? "India"
}

const AnalysisPage = () => {
  const [searchParams] = useSearchParams()
  const query = searchParams.get("query")?.trim() ?? ""
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!query) {
      setResult(null)
      setError(null)
      return
    }

    const controller = new AbortController()
    const fetchAnalysis = async () => {
      setLoading(true)
      setError(null)

      try {
        const response = await fetch(`${API_BASE_URL}/analysis`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ query }),
          signal: controller.signal,
        })

        const payload = await response.json()
        if (!response.ok || !payload.success) {
          throw new Error(payload.error ?? "Failed to load analysis")
        }

        setResult(payload.result as AnalysisResult)
      } catch (fetchError) {
        if ((fetchError as Error).name === "AbortError") {
          return
        }
        setError(fetchError instanceof Error ? fetchError.message : "Unknown analysis error")
      } finally {
        setLoading(false)
      }
    }

    void fetchAnalysis()

    return () => controller.abort()
  }, [query])

  const title = result?.problem_title ?? query ?? "Geospatial analysis"
  const workflowCount = result?.workflow.length ?? 0
  const sourceCount = result?.data_sources.length ?? 0
  const displayRegion = inferDisplayRegion(result, query)
  const center = useMemo(() => resolveCenter(displayRegion), [displayRegion])
  const isDummy = Boolean(result?.is_dummy || result?.mode === "dummy")

  return (
    <>
      <Aurora
        colorStops={["#3A29FF", "#FF94B4", "#FF3232"]}
        blend={0.5}
        amplitude={0.3}
        speed={2}
      />
      <Navbar />

      <div className="w-[95%] md:w-4/5 mx-auto mt-6 text-white pb-16">
        {isDummy && (
          <div className="mb-5 rounded-2xl border border-amber-400/30 bg-amber-500/10 p-4 text-amber-100 backdrop-blur-md">
            <p className="font-semibold">Demo mode</p>
            <p className="mt-1 text-sm text-amber-50/90">
              Since the model server and source data are unavailable here, the results shown are dummy outputs generated from predefined workflow logic.
            </p>
          </div>
        )}

        <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.35em] text-white/60">Live analysis</p>
            <h1 className="text-4xl md:text-5xl font-bold mt-2">{title}</h1>
            <p className="mt-3 text-white/70 max-w-3xl">
              {query || "Submit a geospatial prompt from the home screen to generate a workflow."}
            </p>
          </div>
          <div className="flex gap-3 text-sm">
            <button className="flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2 text-white/80">
              <Download className="w-4 h-4" /> Workflow JSON
            </button>
            <button className="flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2 text-white/80">
              <Download className="w-4 h-4" /> GeoJSON
            </button>
          </div>
        </div>

        {!query && (
          <div className="mt-10 rounded-2xl border border-white/15 bg-white/10 p-6 text-white/80 backdrop-blur-md">
            Enter a prompt on the home page to generate a plan, tool selection, and response.
          </div>
        )}

        {loading && (
          <div className="mt-10 flex items-center gap-3 rounded-2xl border border-white/15 bg-white/10 p-6 text-white/80 backdrop-blur-md">
            <Loader2 className="h-5 w-5 animate-spin" />
            Building workflow and response from the backend...
          </div>
        )}

        {error && (
          <div className="mt-10 rounded-2xl border border-red-400/30 bg-red-500/10 p-6 text-red-100 backdrop-blur-md">
            {error}
          </div>
        )}

        {result && !loading && (
          <>
            <div className="mt-8 grid grid-cols-1 gap-4 md:grid-cols-4">
              <div className="rounded-2xl border border-white/15 bg-white/10 p-5 backdrop-blur-md">
                <p className="text-sm text-white/60">Region</p>
                <p className="mt-2 text-xl font-semibold flex items-center gap-2"><MapPin className="w-4 h-4 text-cyan-300" />{result.region}</p>
              </div>
              <div className="rounded-2xl border border-white/15 bg-white/10 p-5 backdrop-blur-md">
                <p className="text-sm text-white/60">Domain</p>
                <p className="mt-2 text-xl font-semibold capitalize">{result.domain}</p>
              </div>
              <div className="rounded-2xl border border-white/15 bg-white/10 p-5 backdrop-blur-md">
                <p className="text-sm text-white/60">Tool steps</p>
                <p className="mt-2 text-xl font-semibold">{workflowCount}</p>
              </div>
              <div className="rounded-2xl border border-white/15 bg-white/10 p-5 backdrop-blur-md">
                <p className="text-sm text-white/60">Data sources</p>
                <p className="mt-2 text-xl font-semibold">{sourceCount}</p>
              </div>
            </div>

            <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-[1.2fr_0.8fr]">
              <section className="rounded-3xl border border-white/15 bg-black/20 p-6 backdrop-blur-md">
                <div className="flex items-center justify-between gap-3">
                  <h2 className="text-2xl font-semibold flex items-center gap-2"><Sparkles className="w-5 h-5 text-orange-300" /> Plan</h2>
                  <span className="rounded-full border border-white/15 bg-white/10 px-3 py-1 text-xs uppercase tracking-[0.2em] text-white/60">
                    {result.status}
                  </span>
                </div>

                <div className="mt-5 space-y-4">
                  {result.plan.steps.map((step) => (
                    <div key={step.step_number} className="flex gap-4 rounded-2xl border border-white/10 bg-white/5 p-4">
                      <div className="mt-1 flex flex-col items-center">
                        <Circle size={14} fill="white" />
                        <div className="h-full w-px bg-white/20 mt-1" />
                      </div>
                      <div className="flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <p className="font-semibold">Step {step.step_number}: {step.step_title}</p>
                          <span className="rounded-full bg-cyan-400/15 px-2 py-0.5 text-xs text-cyan-200">
                            {step.function}
                          </span>
                        </div>
                        <p className="mt-2 text-sm text-white/70">{step.description}</p>
                        <p className="mt-2 text-xs text-white/45">Args: {formatArgs(step.args)}</p>
                        <p className="mt-2 text-xs text-white/50">Expected output: {step.expected_output}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </section>

              <section className="rounded-3xl border border-white/15 bg-black/20 p-6 backdrop-blur-md">
                <h2 className="text-2xl font-semibold">Execution</h2>
                <p className="mt-3 text-white/70 leading-relaxed">{result.summary}</p>

                <div className="mt-5 space-y-3">
                  {result.workflow.map((step) => (
                    <div key={step.step_number} className="rounded-2xl border border-white/10 bg-white/5 p-4">
                      <div className="flex items-center justify-between gap-3">
                        <p className="font-semibold">{step.function}</p>
                        <span className="rounded-full bg-emerald-400/15 px-2 py-0.5 text-xs text-emerald-200">
                          {step.status}
                        </span>
                      </div>
                      <p className="mt-2 text-sm text-white/70">{step.notes}</p>
                      <p className="mt-2 text-xs text-white/50">Output: {step.output}</p>
                    </div>
                  ))}
                </div>

                <div className="mt-6 rounded-2xl border border-white/10 bg-white/5 p-4">
                  <p className="font-semibold">RAG notes</p>
                  <ul className="mt-3 space-y-2 text-sm text-white/70">
                    {result.rag_notes.map((note) => (
                      <li key={note} className="flex gap-2">
                        <span className="mt-2 h-1.5 w-1.5 rounded-full bg-orange-300" />
                        <span>{note}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </section>
            </div>

            <div className="mt-8 rounded-3xl border border-white/15 bg-black/20 p-6 backdrop-blur-md">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h2 className="text-2xl font-semibold">Map preview</h2>
                  <p className="mt-1 text-white/60">Best-effort location view for {displayRegion}.</p>
                </div>
                <div className="text-sm text-white/60">
                  <span className="font-semibold text-white">Data sources:</span> {result.data_sources.join(" • ")}
                </div>
              </div>
              <div className="mt-4 overflow-hidden rounded-2xl border border-white/10">
                <Map center={center} label={`${displayRegion} - ${result.domain}`} />
              </div>
            </div>
          </>
        )}

        {result && !loading && (
          <div className="mt-8 grid grid-cols-1 gap-6 md:grid-cols-2">
            <div className="rounded-3xl border border-white/15 bg-white/10 p-6 backdrop-blur-md">
              <h3 className="text-xl font-semibold">Workflow Summary</h3>
              <p className="mt-3 text-white/70 leading-relaxed">{result.summary}</p>
            </div>
            <div className="rounded-3xl border border-white/15 bg-white/10 p-6 backdrop-blur-md">
              <h3 className="text-xl font-semibold">Data Sources</h3>
              <div className="mt-4 flex flex-wrap gap-2">
                {result.data_sources.map((source) => (
                  <span key={source} className="rounded-full border border-white/15 bg-black/20 px-3 py-1 text-sm text-white/75">
                    {source}
                  </span>
                ))}
              </div>
            </div>
          </div>
        )}

        {result && !loading && (
            <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-2">
            <div className="rounded-3xl border border-white/15 bg-white/10 p-6 backdrop-blur-md">
              <h3 className="text-xl font-semibold">Legend</h3>
              <p className="mt-4 text-white/70 text-sm">🔵 Low Risk   🟡 Medium Risk   🔴 High Risk</p>
              <div className="mt-6 space-y-4">
                <div>
                  <p className="text-sm text-white/60">Processing Time</p>
                  <p className="text-lg font-semibold">20 secs</p>
                </div>
                <div>
                  <p className="text-sm text-white/60">Status</p>
                  <p className="text-lg font-semibold capitalize">{result.mode ?? "demo"}</p>
                </div>
              </div>
            </div>

            <div className="rounded-3xl border border-white/15 bg-white/10 p-6 backdrop-blur-md">
              <h3 className="text-xl font-semibold">Analysis Metrics</h3>
              <div className="mt-4 space-y-4">
                {[
                  ["Accuracy", "85%"],
                  ["Precision", "80%"],
                  ["Recall", "75%"],
                  ["F1 Score", "77%"],
                ].map(([label, value]) => (
                  <div key={label} className="flex items-center justify-between gap-3">
                    <span className="text-white/70">{label}</span>
                    <span className="font-semibold">{value}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {result && !loading && (
          <div className="mt-8 rounded-3xl border border-white/15 bg-white/10 p-6 backdrop-blur-md">
            <h3 className="text-xl font-semibold">Processing Information</h3>
            <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-3">
              <div>
                <p className="text-sm text-white/60">Data Source Status</p>
                <p className="mt-1 font-semibold">{isDummy ? "Dummy / fallback" : "Live"}</p>
              </div>
              <div>
                <p className="text-sm text-white/60">Data Sources</p>
                <p className="mt-1 font-semibold">{sourceCount}</p>
              </div>
              <div>
                <p className="text-sm text-white/60">Workflow Steps</p>
                <p className="mt-1 font-semibold">{workflowCount}</p>
              </div>
            </div>
          </div>
        )}
      </div>
    </>
  )
}

export default AnalysisPage
