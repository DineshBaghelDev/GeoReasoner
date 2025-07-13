import Navbar from '../customComponents/Navbar/Navbar'
import Aurora from '../customComponents/Aurora'
// import { Input } from "@/components/ui/input"
// import { RetroGrid } from "@/components/magicui/retro-grid";
// import Spline from '@splinetool/react-spline';
import { SearchIcon } from 'lucide-react';
import BlurText from '../customComponents/BlurText';
import { SuggestionCard } from '../customComponents/SuggestionCard';
import {motion} from "framer-motion";
const Home = () => {
  return (
    <>
      <Aurora
        colorStops={["#3A29FF", "#FF94B4", "#FF3232"]}
        blend={0.5}
        amplitude={0.3}
        speed={2}
      />
      <Navbar />

      {/* Query Input Box */}
      <div className='h-[80vh] w-full flex flex-col justify-center items-center'>
        <BlurText
          text="Let's do some Geospatial Analysis!"
          delay={100}
          animateBy="words"
          direction="top"
          className="text-5xl lg:text-7xl font-bold mb-8 text-center mt-40 sm:mt-0"
        />

        <motion.div 
        animate={{ y: 0 }}
        initial={{ y: 100 }}
        transition={{ type: "spring", stiffness: 100, damping: 20 }}
        className='lg:w-1/2 w-4/5 px-1.5 py-2 rounded-full backdrop-blur-3xl mx-auto my-3 backdrop-saturate-100 bg-white/10 border border-white/20 shadow-lg shadow-black/5 flex justify-between items-center gap-1.5'>
          <SearchIcon />
          <input type="text" className='w-full outline-none' placeholder='Enter your query here...' />
        </motion.div>

        <SuggestionCard />

      </div>

      {/* <Spline className='absolute top-1/4 -z-1' scene='https://prod.spline.design/Dp6HAe0KwfYt73Xy/scene.splinecode' /> */}
      {/* 
      <div className="absolute bottom-0 h-[500px] w-full overflow-hidden -z-1">
        <RetroGrid />
      </div> */}

    </>
  )
}

export default Home
