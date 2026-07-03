import { SidebarProvider } from "@/components/ui/sidebar"
import { AppSidebar } from "./AppSidebar"
import { TopNavbar } from "./TopNavbar"
import { Outlet } from "react-router-dom"
import { Toaster } from "sonner"

export function Layout() {
  return (
    <SidebarProvider>
      <div className="flex min-h-screen w-full bg-background font-sans antialiased text-foreground">
        <AppSidebar />
        <div className="flex flex-col flex-1 min-w-0">
          <TopNavbar />
          <main className="flex-1 overflow-auto bg-muted/20">
            <Outlet />
          </main>
        </div>
      </div>
      <Toaster position="bottom-right" />
    </SidebarProvider>
  )
}
