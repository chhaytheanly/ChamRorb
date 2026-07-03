import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from "@/components/ui/sidebar"
import { LayoutDashboard, List, Activity, ShieldAlert, HeartPulse, Settings } from "lucide-react"
import { Link, useLocation } from "react-router-dom"

const navItems = [
  { title: "Dashboard", url: "/", icon: LayoutDashboard },
  { title: "Sessions", url: "/sessions", icon: List },
  { title: "Live Monitor", url: "/live", icon: Activity },
  { title: "Events", url: "/events", icon: ShieldAlert },
  { title: "Health", url: "/health", icon: HeartPulse },
  { title: "Settings", url: "/settings", icon: Settings },
]

export function AppSidebar() {
  const location = useLocation()

  return (
    <Sidebar collapsible="icon">
      <SidebarHeader className="h-14 flex items-center border-b px-4 font-semibold tracking-tight">
        <div className="flex items-center gap-2 overflow-hidden">
          <div className="h-6 w-6 rounded-md bg-primary text-primary-foreground flex items-center justify-center font-bold text-xs">
            <img src="/public/aifarm_logo.jpg" alt="PyFarm Control" className="h-full w-full object-contain" />
          </div>
          <span className="truncate group-data-[collapsible=icon]:hidden">
            PyFarm Control
          </span>
        </div>
      </SidebarHeader>
      <SidebarContent>
        <SidebarGroup>
          <SidebarGroupLabel>Menu</SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu>
              {navItems.map((item) => (
                <SidebarMenuItem key={item.title}>
                  <SidebarMenuButton asChild isActive={location.pathname === item.url} tooltip={item.title}>
                    <Link to={item.url}>
                      <item.icon />
                      <span>{item.title}</span>
                    </Link>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>
      <SidebarFooter className="border-t p-4 group-data-[collapsible=icon]:p-2 group-data-[collapsible=icon]:items-center">
        <div className="text-xs text-muted-foreground group-data-[collapsible=icon]:hidden">
          v1.0.0
        </div>
      </SidebarFooter>
    </Sidebar>
  )
}
