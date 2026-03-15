import io

with io.open('src/App.jsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace React imports
content = content.replace("import { useState, useRef, useCallback, useMemo } from 'react'", 
                          "import { useState, useRef, useCallback, useMemo, useEffect } from 'react'")

# Replace engine initialization and local storage
init_old = """  const [engine] = useState(() => createEngine(TOTAL_ROWS, TOTAL_COLS))
  const [version, setVersion] = useState(0)
  const [selectedCell, setSelectedCell] = useState(null)
  const [editingCell, setEditingCell] = useState(null)
  const [editValue, setEditValue] = useState('')
  // Cell styles are stored separately from engine data
  // Format: { "row,col": { bold: bool, italic: bool, ... } }
  const [cellStyles, setCellStyles] = useState({})"""

init_new = """  const [engine] = useState(() => {
    const e = createEngine(TOTAL_ROWS, TOTAL_COLS)
    try {
      const saved = localStorage.getItem('WORKELATE_SHEET')
      if (saved) e.importState(JSON.parse(saved).engineState)
    } catch(err) {}
    return e
  })
  const [version, setVersion] = useState(0)
  const [selectedCell, setSelectedCell] = useState(null)
  const [selectionEnd, setSelectionEnd] = useState(null)
  const [isSelecting, setIsSelecting] = useState(false)
  const [editingCell, setEditingCell] = useState(null)
  const [editValue, setEditValue] = useState('')
  const [sortConfig, setSortConfig] = useState(null)
  const [filters, setFilters] = useState({})
  
  const [cellStyles, setCellStyles] = useState(() => {
    try {
      const saved = localStorage.getItem('WORKELATE_SHEET')
      if (saved) return JSON.parse(saved).styles || {}
    } catch(err) {}
    return {}
  })

  useEffect(() => {
    const d = setTimeout(() => {
       try {
         localStorage.setItem('WORKELATE_SHEET', JSON.stringify({
           engineState: engine.exportState(),
           styles: cellStyles
         }))
       } catch (err) {}
    }, 500)
    return () => clearTimeout(d)
  }, [version, cellStyles])"""

content = content.replace(init_old, init_new)

# Add Derived state (visibleRowIndices)
derived_old = """  // ────── Derived state ──────

  const selectedCellStyle = useMemo(() => {"""

derived_new = """  // ────── Derived state ──────

  useEffect(() => {
    const handleCopy = (e) => {
      if (editingCell) return
      if (!selectedCell) return
      if (window.getSelection()?.toString()) return // let user copy text if they selected it
      e.preventDefault()
      
      const startR = Math.min(selectedCell.r, selectionEnd?.r ?? selectedCell.r)
      const endR = Math.max(selectedCell.r, selectionEnd?.r ?? selectedCell.r)
      const startC = Math.min(selectedCell.c, selectionEnd?.c ?? selectedCell.c)
      const endC = Math.max(selectedCell.c, selectionEnd?.c ?? selectedCell.c)
      
      const rowsData = []
      for (let r = startR; r <= endR; r++) {
        const rowData = []
        for (let c = startC; c <= endC; c++) {
          const cellData = engine.getCell(r, c)
          const val = cellData.computed !== null && cellData.computed !== '' ? cellData.computed : cellData.raw
          rowData.push(val)
        }
        rowsData.push(rowData.join('\\t'))
      }
      e.clipboardData.setData('text/plain', rowsData.join('\\n'))
    }
    
    const handlePaste = (e) => {
      if (editingCell) return
      if (!selectedCell) return
      e.preventDefault()
      
      const pasteData = e.clipboardData.getData('text/plain')
      if (!pasteData) return
      
      const matrix = pasteData.split(/\\r?\\n/).map(row => row.split('\\t'))
      if (engine.pasteCells(selectedCell.r, selectedCell.c, matrix)) {
        forceRerender()
      }
    }
    
    document.addEventListener('copy', handleCopy)
    document.addEventListener('paste', handlePaste)
    return () => {
      document.removeEventListener('copy', handleCopy)
      document.removeEventListener('paste', handlePaste)
    }
  }, [selectedCell, selectionEnd, editingCell, engine, forceRerender])

  const visibleRowIndices = useMemo(() => {
    let indices = Array.from({ length: engine.rows }, (_, i) => i)
    if (Object.keys(filters).length > 0) {
      indices = indices.filter(r => {
        for (const [cStr, filterVal] of Object.entries(filters)) {
          if (!filterVal) continue
          const c = parseInt(cStr, 10)
          const cell = engine.getCell(r, c)
          const valStr = String(cell.computed !== null && cell.computed !== '' ? cell.computed : cell.raw).toLowerCase()
          if (!valStr.includes(filterVal.toLowerCase())) return false
        }
        return true
      })
    }
    if (sortConfig) {
      indices.sort((a, b) => {
        const cellA = engine.getCell(a, sortConfig.col)
        const cellB = engine.getCell(b, sortConfig.col)
        let valA = cellA.computed !== null && cellA.computed !== '' ? cellA.computed : cellA.raw
        let valB = cellB.computed !== null && cellB.computed !== '' ? cellB.computed : cellB.raw
        if (typeof valA === 'number' && typeof valB === 'number') {
           return sortConfig.direction === 'asc' ? valA - valB : valB - valA
        }
        valA = String(valA || '')
        valB = String(valB || '')
        return sortConfig.direction === 'asc' ? valA.localeCompare(valB) : valB.localeCompare(valA)
      })
    }
    return indices
  }, [engine, version, sortConfig, filters])

  const toggleSort = useCallback((colIndex) => {
    setSortConfig(prev => {
      if (!prev || prev.col !== colIndex) return { col: colIndex, direction: 'asc' }
      if (prev.direction === 'asc') return { col: colIndex, direction: 'desc' }
      return null
    })
  }, [])

  const updateFilter = useCallback((colIndex, val) => {
    setFilters(prev => {
      const next = { ...prev }
      if (!val) delete next[colIndex]
      else next[colIndex] = val
      return next
    })
  }, [])

  const selectedCellStyle = useMemo(() => {"""

content = content.replace(derived_old, derived_new)

# Table Header
th_old = """                {Array.from({ length: engine.cols }, (_, colIndex) => (
                  <th key={colIndex} className="col-header">
                    {getColumnLabel(colIndex)}
                  </th>
                ))}"""

th_new = """                {Array.from({ length: engine.cols }, (_, colIndex) => (
                  <th key={colIndex} className="col-header">
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span>{getColumnLabel(colIndex)}</span>
                      <button 
                        style={{ cursor: 'pointer', background: 'transparent', border: 'none', fontSize: '12px' }} 
                        onClick={() => toggleSort(colIndex)}>
                        {sortConfig?.col === colIndex ? (sortConfig.direction === 'asc' ? '↑' : '↓') : '↕'}
                      </button>
                    </div>
                    <input 
                      type="text" 
                      placeholder="Filter..." 
                      value={filters[colIndex] || ''} 
                      onChange={(e) => updateFilter(colIndex, e.target.value)}
                      style={{ width: '100%', boxSizing: 'border-box', fontSize: '11px', padding: '2px', marginTop: '4px', fontWeight: 'normal' }}
                    />
                  </th>
                ))}"""

content = content.replace(th_old, th_new)

# Table Body Iterator
tbody_old = """            <tbody>
              {Array.from({ length: engine.rows }, (_, rowIndex) => ("""

tbody_new = """            <tbody onMouseLeave={() => setIsSelecting(false)} onMouseUp={() => setIsSelecting(false)}>
              {visibleRowIndices.map((rowIndex) => ("""

content = content.replace(tbody_old, tbody_new)

# Table Cell Selection/Drag Logic
cell_mouse_old = """                      <td
                        key={colIndex}
                        className={`cell ${isSelected ? 'selected' : ''}`}
                        style={{ background: style.bg || 'white' }}
                        onMouseDown={(e) => { e.preventDefault(); handleCellClick(rowIndex, colIndex) }}
                      >"""

cell_mouse_new = """                      <td
                        key={colIndex}
                        className={`cell ${isSelected ? 'selected' : ''} ${selectedCell && selectionEnd && rowIndex >= Math.min(selectedCell.r, selectionEnd.r) && rowIndex <= Math.max(selectedCell.r, selectionEnd.r) && colIndex >= Math.min(selectedCell.c, selectionEnd.c) && colIndex <= Math.max(selectedCell.c, selectionEnd.c) ? 'in-range' : ''}`}
                        style={{ background: style.bg || 'white' }}
                        onMouseDown={(e) => { 
                          if (e.target.tagName !== 'INPUT') e.preventDefault(); 
                          setIsSelecting(true);
                          setSelectionEnd({ r: rowIndex, c: colIndex });
                          handleCellClick(rowIndex, colIndex);
                        }}
                        onMouseEnter={() => {
                          if (isSelecting && !editingCell) setSelectionEnd({ r: rowIndex, c: colIndex });
                        }}
                        onMouseUp={() => setIsSelecting(false)}
                      >"""

content = content.replace(cell_mouse_old, cell_mouse_new)

with io.open('src/App.jsx', 'w', encoding='utf-8') as f:
    f.write(content)
