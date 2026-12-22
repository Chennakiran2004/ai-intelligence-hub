export function Loading({ label = 'Loading your workspace' }: { label?: string }) { return <div className="loading-state"><span className="loader" /><span>{label}</span></div> }
