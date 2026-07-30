import { useTranslation } from "react-i18next"
import { SidebarTrigger } from "@/components/ui/sidebar"
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from "@/components/ui/breadcrumb"
import { useLocation } from "react-router-dom"
import React from "react"
import { useWebSocket } from "@/providers/WebSocketProvider"
import { StatusBadge } from "@/components/common/StatusBadge"
import { ModeToggle } from "@/components/ModeToggle"
import LanguageToggle from "@/components/LanguageToggle"

export function TopNavbar() {
  const { t } = useTranslation()
  const location = useLocation()
  const { connected, liveCount } = useWebSocket()

  const pathnames = location.pathname.split('/').filter((x) => x)
  const isHome = pathnames.length === 0
  const title = isHome ? t('topNavbar.dashboard') : pathnames[0].charAt(0).toUpperCase() + pathnames[0].slice(1)

  return (
    <header className="sticky top-0 z-30 flex h-14 items-center gap-4 border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 px-4 sm:px-6">
      <SidebarTrigger />
      <div className="flex flex-1 items-center gap-4">
        <Breadcrumb className="hidden sm:block">
          <BreadcrumbList>
            <BreadcrumbItem>
              <BreadcrumbLink href="/">{t('topNavbar.home')}</BreadcrumbLink>
            </BreadcrumbItem>
            {!isHome && (
              <React.Fragment>
                <BreadcrumbSeparator />
                <BreadcrumbItem>
                  <BreadcrumbPage className="capitalize">{title}</BreadcrumbPage>
                </BreadcrumbItem>
              </React.Fragment>
            )}
          </BreadcrumbList>
        </Breadcrumb>
      </div>

      <div className="flex items-center gap-3">
        {liveCount > 0 && (
          <div className="hidden sm:flex items-center gap-1.5 text-xs text-muted-foreground bg-muted/50 px-2 py-1 rounded-md">
            <span className="font-mono font-semibold tabular-nums">{liveCount}</span>
            <span>{t('topNavbar.counted')}</span>
          </div>
        )}

        <StatusBadge
          status={connected ? "online" : "offline"}
          label={connected ? t('topNavbar.connected') : t('topNavbar.disconnected')}
          pulse={connected}
        />

        <LanguageToggle />
        <ModeToggle />
      </div>
    </header>
  )
}
