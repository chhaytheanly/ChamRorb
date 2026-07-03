# Build a Minimalist Admin Dashboard (Shadcn/UI)

## Goal

Build a production-quality admin dashboard for a Fastener Counter System.

The UI should follow the **shadcn/ui design philosophy**:

- Minimal
- Clean
- Spacious
- Enterprise looking
- Soft borders
- Neutral colors
- Large typography
- No unnecessary gradients
- No flashy animations
- Similar feeling to Vercel Dashboard, Stripe Dashboard, Trigger.dev, Clerk Dashboard

Use:

- Next.js 15 App Router
- TypeScript
- TailwindCSS
- shadcn/ui
- TanStack Table
- React Hook Form
- Zod
- React Query (TanStack Query)
- Zustand (optional)
- Lucide Icons
- Recharts
- Sonner for toast
- date-fns

---

# Overall Layout

Create a dashboard with:

```
----------------------------------------
 Sidebar
----------------------------------------
 Dashboard
 Sessions
 Live Monitor
 Events
 Health
 Settings
----------------------------------------

          Top Navbar
----------------------------------------

Content
```

Sidebar should be collapsible.

Navbar contains

- breadcrumb
- current session
- connection status
- operator
- avatar menu

---

# Dashboard Page

Show KPI Cards.

Cards:

- Running Session
- Current Count
- Current FPS
- Camera Status
- Redis Status
- Last Event Time

Use shadcn Card.

Example

```
-----------------------------------
Running Session

Morning Shift A

ACTIVE
-----------------------------------
```

---

Below that

Charts

- Count over time
- FPS over time
- Detection latency

Use Recharts.

---

# Sessions Page

This is the main page.

Top Right

```
+ New Session
```

using shadcn Dialog.

Dialog fields

Session Name

Operator

Notes

Buttons

Cancel

Start Session

---

Starting session calls

POST

```
/session/start
```

Body

```
{
 name,
 operator
}
```

After success

- toast
- refresh table
- navigate to live monitor

---

Sessions Table

Use TanStack Table.

Columns

| Session | Operator | Started | Ended | Status | Total Count | Actions |

Actions

View

Stop

Delete

Status badges

Running

Completed

Failed

Paused

Use shadcn Badge.

Searching

Sorting

Pagination

Column visibility

Filtering

Everything should follow official shadcn Data Table example.

---

Stop Session

Click Stop

Confirmation Dialog

```
Stop current session?

This operation will end counting.
```

Buttons

Cancel

Stop Session

Calls

POST

```
/session/stop
```

---

# Live Monitor

This is the most important page.

Layout

```
-----------------------------------
Camera Feed

(large video)

-----------------------------------

Right Panel

Session Card

Count

FPS

Inference

Detections

Redis

Camera

Health

Buttons
```

Buttons

Pause Counting

Resume Counting

Reset Counter

Take Snapshot

Stop Session

Each button uses shadcn Button.

Danger buttons use destructive variant.

---

Below camera

Recent Events

Table

Timestamp

Event

Count

Track ID

Confidence

Scrollable.

---

# Camera Stream

Support MJPEG/WebRTC placeholder.

Large rounded container.

Overlay

Current Count

FPS

Session Name

Detection Time

Camera Status

Exactly like industrial monitoring software.

---

# Health Page

Cards

Camera Connected

Redis Connected

Detector Running

Tracker Running

CPU

Memory

GPU

Temperature

Uptime

Each card

Green

Yellow

Red

Status badge.

---

Health Timeline

Line chart

FPS

Latency

CPU

---

# Events Page

Table

Timestamp

Session

Event Type

Track ID

Count

Metadata

Searchable

Filterable

Export CSV

Uses TanStack Table.

---

# Settings Page

Sections

Detector

Confidence Slider

Infer Every

Model

Tracker

Tracker Threshold

Max Age

Counter

Mode

Polygon

Zone

Line

Camera

Resolution

FPS

Depth

Redis

Host

Port

Channel

Each section inside Card.

Forms use

React Hook Form

Zod

shadcn Form

Input

Textarea

Select

Slider

Switch

Separator

Save button.

---

# Components

Create reusable components.

```
SessionCard

StatusBadge

HealthCard

MetricCard

PageHeader

DataTable

AppSidebar

TopNavbar

ConfirmDialog

LiveCounter

CameraFeed

EventTimeline

SessionDialog

HealthIndicator

StatChart

RedisStatus

CameraStatus
```

---

# Design Rules

Everything must use shadcn components.

Use

Card

Button

Badge

Table

Dropdown Menu

Dialog

Popover

Hover Card

Tabs

Separator

Scroll Area

Input

Textarea

Label

Switch

Checkbox

Slider

Skeleton

Tooltip

Command

Select

Alert

Alert Dialog

Avatar

Breadcrumb

Calendar

Pagination

Sheet

Resizable Panels

Collapsible Sidebar

Accordion

Toast

Context Menu where appropriate.

---

# API Layer

Create

```
services/
    session.ts
    health.ts
    events.ts
```

Session Service

```
startSession()

stopSession()

getSessions()

getSession()

deleteSession()
```

React Query hooks

```
useSessions()

useSession()

useHealth()

useEvents()

useStartSession()

useStopSession()
```

---

# Live Updates

Use WebSocket or Redis pub/sub gateway.

Subscribe to

```
session.started

session.stopped

counter.updated

counter.reset

health.updated

camera.connected

camera.disconnected
```

Automatically update UI.

No refresh button.

---

# Folder Structure

```
app/

components/

components/dashboard

components/session

components/live

components/events

components/health

components/settings

components/common

hooks/

services/

types/

lib/

store/

providers/

```

---

# UX Requirements

Everything should feel like a professional SaaS dashboard.

Spacing should follow shadcn defaults.

No excessive colors.

Neutral palette.

Rounded-xl cards.

Soft shadows.

Consistent padding.

Loading skeletons.

Optimistic updates.

Error boundaries.

Empty states.

Search.

Keyboard shortcuts.

Responsive.

Dark mode.

Light mode.

---

# Nice Touches

Add:

- keyboard shortcut to create session (⌘N / Ctrl+N)
- command palette
- breadcrumb
- collapsible sidebar
- session timer
- live count animation
- reconnect indicator
- online/offline badge
- copy session id
- export session JSON
- fullscreen camera
- refresh latency indicator
- beautiful empty states
- subtle hover animations
- loading shimmer
- sticky table header
- resizable panels
- draggable sidebar width
- recent activity timeline

---

# Code Quality Requirements

- Feature-based architecture
- Strict TypeScript
- Reusable components
- No duplicated code
- Strong typing for API models
- Proper loading/error states
- Accessible components (ARIA compliant)
- Mobile responsive
- Clean separation of UI, hooks, services, and state
- Follow shadcn/ui best practices and official component patterns
- Use TanStack Table for every data table
- Use React Hook Form + Zod for every form
- Use React Query for all API communication
- Use Sonner for notifications
- Use Lucide icons consistently
- Prefer composition over prop drilling
- Write maintainable, production-ready code with clear folder organization

The final result should resemble a modern industrial monitoring dashboard comparable in quality to Vercel, Trigger.dev, Clerk, or Linear, while remaining minimalist and fully aligned with the shadcn/ui aesthetic.