const paths = {
  news: 'M4 5h13v14H6a2 2 0 0 1-2-2zM17 9h3v8a2 2 0 0 1-2 2M7 9h7M7 13h7M7 16h4',
  ask: 'M21 12a8 8 0 0 1-8 8H4l2-3a8 8 0 1 1 15-5zM9.5 10a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .8-1 1.5M12 16.5v.1',
  saved: 'M6 4h12v17l-6-4-6 4z',
  topics: 'M4 7h10M18 7h2M4 17h4M12 17h8M16 5v4M10 15v4',
  alerts: 'M6 16V11a6 6 0 0 1 12 0v5l2 2H4zM10 21h4',
  share: 'M12 15V4M8 8l4-4 4 4M5 13v7h14v-7',
  search: 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4-4',
  back: 'M15 5l-7 7 7 7',
  close: 'M6 6l12 12M18 6L6 18',
}

export function Icon({ name, filled = false }: { name: keyof typeof paths; filled?: boolean }) {
  return <svg className="icon" viewBox="0 0 24 24" fill={filled ? 'currentColor' : 'none'} stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[name]} /></svg>
}
