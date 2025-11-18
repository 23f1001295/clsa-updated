import './globals.css'
import { ReactNode } from "react"

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        {/* Sidebar, topbar, theme provider, etc goes here */}
        {children}
      </body>
    </html>
  )
}