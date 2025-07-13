import { Route, Routes } from "react-router"
import Home from "./pages/Home"
import AnalysisPage from "./pages/Analysis/AnalysisPage"
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from "./components/ui/sheet"


function App() {
  return (
    <>
      <Sheet >
        <SheetContent side="left" className="w-[300px]">
          <SheetHeader>
            <SheetTitle>Chat History</SheetTitle>
            <SheetDescription>
              No chats yet. Start a new analysis to see the chat history here.
            </SheetDescription>
          </SheetHeader>
        </SheetContent>


          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/analysis" element={<AnalysisPage />} />
          </Routes>
      </Sheet>
    </>
  )
}

export default App
