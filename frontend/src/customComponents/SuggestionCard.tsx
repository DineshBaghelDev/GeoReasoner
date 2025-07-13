import {
  Card,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"

export function SuggestionCard() {
  return (
    <div className="flex flex-wrap gap-4 justify-center items-center p-5 w-screen mt-6">

    <Card className="w-80 hover:scale-105 hover:bg-[#5959593f]">
      <CardHeader>
        <CardTitle>Flood Analysis</CardTitle>
        <CardDescription>
          Flood prone regions in Kerala
        </CardDescription>
        </CardHeader>
    </Card>

    <Card className="w-80 hover:scale-105 hover:bg-[#5959593f]">
      <CardHeader>
        <CardTitle>Suitability check</CardTitle>
        <CardDescription>
          Suitable places for schools in Odisha
        </CardDescription>
        </CardHeader>
    </Card>

    <Card className="w-80 hover:scale-105 hover:bg-[#5959593f]">
      <CardHeader>
        <CardTitle>Cyclone test</CardTitle>
        <CardDescription>
          Cyclone prone regions in Tamil Nadu
        </CardDescription>
        </CardHeader>
    </Card>


    </div>
  )
}
