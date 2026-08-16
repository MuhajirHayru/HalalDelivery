import { Outlet } from 'react-router-dom'
import { Navbar } from '@/components/features/navbar'
import { Footer } from '@/components/features/footer'
import { AIAssistant } from '@/components/features/ai-assistant'

function AppLayout() {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1">
        <Outlet />
      </main>
      <Footer />
      <AIAssistant />
    </div>
  )
}

export default AppLayout
