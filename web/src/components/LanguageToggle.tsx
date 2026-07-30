"use client"

import { Languages } from "lucide-react"
import { useTranslation } from "react-i18next"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuLabel,
  DropdownMenuRadioGroup,
  DropdownMenuRadioItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

const languageToggle = () => {
  const { t, i18n } = useTranslation()

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="outline">
          <Languages className="h-4 w-4" />
          {t('languageToggle.buttonLabel')}
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent className="w-48">
        <DropdownMenuLabel>{t('languageToggle.selectLabel')}</DropdownMenuLabel>
        <DropdownMenuSeparator />
        <DropdownMenuRadioGroup
          onValueChange={(val) => i18n.changeLanguage(val)}
          value={i18n.language}
        >
          <DropdownMenuRadioItem value="en">
            <span className="flex items-center gap-2">
              <span>🇺🇸</span>
              <span>{t('languageToggle.english')}</span>
            </span>
          </DropdownMenuRadioItem>
          <DropdownMenuRadioItem value="kh">
            <span className="flex items-center gap-2">
              <span>🇰🇭</span>
              <span>{t('languageToggle.khmer')}</span>
            </span>
          </DropdownMenuRadioItem>
        </DropdownMenuRadioGroup>
      </DropdownMenuContent>
    </DropdownMenu>
  )
}

export default languageToggle;
