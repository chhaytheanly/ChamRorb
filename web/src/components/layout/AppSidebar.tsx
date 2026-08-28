import { useTranslation } from "react-i18next"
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
import {
  DropdownMenu,
  DropdownMenuTrigger,
  DropdownMenuContent,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuItem,
} from "@/components/ui/dropdown-menu"
import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { LayoutDashboard, List, Activity, ShieldAlert, HeartPulse, Settings, LogOut, Package, ArrowLeftRight } from "lucide-react"
import { Link, useLocation } from "react-router-dom"
import { useAuth } from "@/providers/AuthProvider"

const navItems = [
  { titleKey: "sidebar.dashboard", url: "/", icon: LayoutDashboard },
  { titleKey: "sidebar.sessions", url: "/sessions", icon: List },
  { titleKey: "sidebar.liveMonitor", url: "/live", icon: Activity },
  { titleKey: "sidebar.events", url: "/events", icon: ShieldAlert },
  { titleKey: "sidebar.inventory", url: "/inventory", icon: Package },
  { titleKey: "sidebar.stockMoves", url: "/stock-moves", icon: ArrowLeftRight },
  { titleKey: "sidebar.health", url: "/health", icon: HeartPulse },
  { titleKey: "sidebar.settings", url: "/settings", icon: Settings },
]

export function AppSidebar() {
  const { t } = useTranslation()
  const location = useLocation()
  const { user, logout } = useAuth()

  const initials = user?.email
    ? user.email.charAt(0).toUpperCase()
    : "U"

  return (
    <Sidebar collapsible="icon">
      <SidebarHeader className="h-14 flex items-center border-b px-4 font-semibold tracking-tight">
        <div className="flex items-center gap-2 overflow-hidden translate-y-1">
          <div className="h-8 w-8 rounded-md bg-primary text-primary-foreground flex items-center justify-center font-bold text-xs">
            <img src="/aifarm_logo.jpg" alt={t('sidebar.brand')} className="h-full w-full object-contain" />
          </div>
          <span className="truncate group-data-[collapsible=icon]:hidden font-preahvihear">
            {t('sidebar.brand')}
          </span>
        </div>
      </SidebarHeader>
      <SidebarContent>
        <SidebarGroup>
          <SidebarGroupLabel>{t('sidebar.menu')}</SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu>
              {navItems.map((item) => (
                <SidebarMenuItem key={item.titleKey}>
                  <SidebarMenuButton asChild isActive={location.pathname === item.url} tooltip={t(item.titleKey)}>
                    <Link to={item.url}>
                      <item.icon />
                      <span>{t(item.titleKey)}</span>
                    </Link>
                  </SidebarMenuButton>
                </SidebarMenuItem>
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>
      <SidebarFooter className="border-t p-4 group-data-[collapsible=icon]:p-2 group-data-[collapsible=icon]:items-center">
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <button className="flex items-center gap-3 w-full rounded-md hover:bg-accent p-2 transition-colors group-data-[collapsible=icon]:p-0 group-data-[collapsible=icon]:justify-center">
              <Avatar className="h-8 w-8">
                <AvatarFallback className="text-xs">{initials}</AvatarFallback>
              </Avatar>
              <div className="flex flex-col text-left group-data-[collapsible=icon]:hidden">
                <span className="text-sm font-medium truncate max-w-[130px]">
                  {user?.email?.split("@")[0] || t('sidebar.user')}
                </span>
                <span className="text-xs text-muted-foreground truncate max-w-[130px]">
                  {user?.email || ""}
                </span>
              </div>
            </button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" side="top" className="w-48">
            <DropdownMenuLabel>{t('sidebar.myAccount')}</DropdownMenuLabel>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={logout} className="cursor-pointer text-destructive focus:text-destructive">
              <LogOut className="mr-2 h-4 w-4" />
              {t('sidebar.logout')}
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </SidebarFooter>
    </Sidebar>
  )
}
