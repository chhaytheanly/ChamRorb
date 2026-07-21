**UI REFACTORING PROMPT:**

You are refactoring a PyQt6 application using qfluentwidgets to achieve a **minimalist, modern Fluent Design** interface. The current UI suffers from severe "box-on-box-on-box" visual clutter with excessive nested borders and containers.

**CURRENT PROBLEMS:**
1. Too many nested QGroupBox, QFrame, and bordered containers creating visual heaviness
2. Excessive borders and shadows on every section
3. Redundant spacing and margins compounding visual clutter
4. Overuse of container widgets that create "boxes within boxes"

**DESIGN GOALS:**
- **Flat, clean aesthetic** aligned with Windows 11 Fluent Design
- **Remove visual borders** - use whitespace and typography for hierarchy instead
- **Minimal chrome** - eliminate unnecessary frames, group boxes, and borders
- **Breathing room** - generous, consistent spacing without nested containers
- **Focus on content** - UI chrome should recede, content should dominate

**SPECIFIC TECHNICAL REQUIREMENTS:**

1. **Replace QTabWidget with Pivot + QStackedWidget:**
   - Remove all QTabWidget instances
   - Use `qfluentwidgets.Pivot` for tab navigation (borderless, text-only tabs)
   - Pair with `QStackedWidget` for content areas
   - Example:
   ```python
   from qfluentwidgets import Pivot
   from PyQt6.QtWidgets import QStackedWidget
   
   pivot = Pivot()
   stacked = QStackedWidget()
   # No borders, clean separation
   ```

2. **Eliminate QGroupBox:**
   - Replace with `qfluentwidgets.SettingCardGroup` for settings forms
   - Or use simple `QLabel` headers (SubtitleLabel/CaptionLabel) followed by content
   - Never use QGroupBox just for visual grouping

3. **Flatten Containers:**
   - Set `frame.setFrameShape(QFrame.Shape.NoFrame)` on all QFrame widgets
   - Remove borders from all widgets via stylesheet:
   ```css
   QWidget {
       border: none;
       background: transparent;
   }
   QGroupBox {
       border: none;
       margin-top: 0;
       padding-top: 0;
   }
   ```

4. **Control Margins Aggressively:**
   - Set margins ONCE at the top-level container only
   - Child layouts should have `setContentsMargins(0, 0, 0, 0)`
   - Use `layout.setSpacing(12-16)` for consistent vertical rhythm
   - Prevent nested layouts from adding their own margins

5. **Use Fluent Components:**
   - `SettingCardGroup` + `SettingCard` for configuration forms
   - `SubtitleLabel`, `BodyLabel`, `CaptionLabel` for typography hierarchy
   - `LineEdit`, `ComboBox`, `SpinBox` from qfluentwidgets (not PyQt6)
   - `PrimaryPushButton` for primary actions, `PushButton` for secondary

6. **Visual Hierarchy Without Borders:**
   - Use font weight (600-700 for headers, 400 for body)
   - Use font size scaling (18px headers, 13px body, 12px captions)
   - Use subtle background colors (#FAFAFA for sections, not white boxes)
   - Use 1px dividers only when absolutely necessary (rgba(0,0,0,0.06))

7. **Specific Styling Rules:**
   ```css
   /* Remove all default borders */
   QTabWidget::pane { border: none; }
   QGroupBox { border: none; font-weight: 600; }
   QFrame { border: none; }
   
   /* Clean section separation */
   QWidget#section {
       background: #FAFAFA;
       border-radius: 8px;
       padding: 16px;
   }
   
   /* Minimal dividers */
   Line {
       background: rgba(0, 0, 0, 0.06);
       max-height: 1px;
   }
   ```

**ACCEPTANCE CRITERIA:**
- [ ] No visible nested borders or frames
- [ ] Pivot navigation instead of QTabWidget
- [ ] SettingCardGroup instead of QGroupBox for forms
- [ ] Single level of visual hierarchy (no boxes within boxes)
- [ ] Consistent 16-24px outer margins, 12-16px spacing
- [ ] Typography and whitespace create hierarchy, not borders
- [ ] UI looks like Windows 11 Settings app, not Windows 95

**REFERENCE:**
Study the Windows 11 Settings app design language - flat sections, subtle backgrounds, no borders, typography-driven hierarchy, generous whitespace.
