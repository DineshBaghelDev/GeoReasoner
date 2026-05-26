import { NavigationMenu, NavigationMenuItem, NavigationMenuLink, NavigationMenuList } from "@/components/ui/navigation-menu"
import { AuroraText } from "@/components/magicui/aurora-text";
import { Button } from "@/components/ui/button";
import {motion} from "framer-motion";
import { SheetTrigger } from "@/components/ui/sheet";
import { PanelLeftOpen } from "lucide-react";

const Navbar = () => {
  return (
    <div className="w-full flex items-center justify-center md:gap-5 gap-2.5">
    <SheetTrigger asChild>
    <motion.button
    animate={{ y: 0 }}
    initial={{ y: -100 }}
    transition={{ type: "spring", stiffness: 100, damping: 20 }}
    className="w-12 h-12 rounded-full backdrop-blur-3xl my-3 backdrop-saturate-100 bg-white/10 border border-white/20 shadow-lg shadow-black/5 flex justify-center items-center position-sticky top-0 z-50 hover:bg-white/20 active:bg-white/30 transition-colors duration-200">
    <PanelLeftOpen size={20} />
    </motion.button>
    </SheetTrigger>
    
    <motion.nav
    animate={{ y: 0 }}
    initial={{ y: -100 }}
    transition={{ type: "spring", stiffness: 100, damping: 20 }}
    className="lg:w-11/12 w-4/5 px-5 py-1.5 rounded-full backdrop-blur-3xl my-3 backdrop-saturate-100 bg-white/10 border border-white/20 shadow-lg shadow-black/5 flex justify-between items-center position-sticky top-0 z-50">
    
    
    <h1 className="font-bold text-2xl">Geo<AuroraText>Reasoner</AuroraText></h1>
    
    <NavigationMenu className="hidden md:inline">
        <NavigationMenuList>
            <NavigationMenuItem>
            <NavigationMenuLink href="/">Home</NavigationMenuLink>
            </NavigationMenuItem>
            <NavigationMenuItem>
            <NavigationMenuLink href="/about">About</NavigationMenuLink>
            </NavigationMenuItem>
            <NavigationMenuItem>
            <NavigationMenuLink href="/contact">API</NavigationMenuLink>
            </NavigationMenuItem>
            <NavigationMenuItem>
            <NavigationMenuLink href="/contact">Pricing</NavigationMenuLink>
            </NavigationMenuItem>
        </NavigationMenuList>
    </NavigationMenu>

    <div className="sm:flex gap-2.5 lg:gap-5 hidden">
    {/* <Button variant={'secondary'}>Start Tour</Button> */}
    <Button variant={'outline'}>Login</Button>
    <Button>Sign Up</Button>
    </div>
    </motion.nav>
    </div>
  )
}

export default Navbar
