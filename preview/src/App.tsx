import * as Components from './components/Generated'

function App() {
  const entries = Object.entries(Components).filter(
    ([, value]) => typeof value === 'function'
  )

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <h1 className="text-2xl font-bold mb-6">Component Preview</h1>
      <div className="space-y-6">
        {entries.map(([name, Component]) => (
          <div key={name}>
            <p className="text-sm text-gray-500 mb-2">&lt;{name} /&gt;</p>
            <Component />
          </div>
        ))}
      </div>
    </div>
  )
}

export default App
