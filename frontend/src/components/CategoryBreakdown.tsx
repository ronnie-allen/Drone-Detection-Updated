interface CategoryBreakdownProps {
  categories: Record<string, number>
}

export function CategoryBreakdown({ categories }: CategoryBreakdownProps) {
  const entries = Object.entries(categories).filter(([, count]) => count > 0)
  if (entries.length === 0) return null

  return (
    <div className="mt-8 pt-8 border-t border-gray-700">
      <h3 className="text-lg font-semibold mb-4">Classification Breakdown</h3>
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-3">
        {entries.map(([name, count]) => (
          <div
            key={name}
            className="flex items-center justify-between px-4 py-3 bg-bg-secondary rounded-lg border border-gray-700 hover:border-accent-primary hover:-translate-y-0.5 transition-all duration-300"
          >
            <span className="font-medium text-white">{name}</span>
            <span className="bg-accent-primary text-bg-primary px-2 py-0.5 rounded-full text-xs font-bold">
              {count}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}
