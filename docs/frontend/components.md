# Frontend Components

## Template Structure

```
frontend/
├── templates/
│   ├── base.html           # Main layout (header, footer)
│   ├── partials/           # Reusable components
│   │   ├── navbar.html
│   │   ├── footer.html
│   │   └── alert.html
│   └── pages/              # Page templates
│       ├── home.html
│       ├── login.html
│       └── devices.html
└── static/
    ├── css/app.css
    └── js/app.js
```

## Base Template

All pages extend `base.html`:

```html
{% extends "base.html" %}

{% block title %}Page Title{% endblock %}

{% block content %}
    <h1>My Page</h1>
{% endblock %}
```

### Available Blocks

| Block | Description |
|-------|-------------|
| `title` | Page title (appears in browser tab) |
| `head` | Extra head content (CSS, meta) |
| `content` | Main page content |
| `scripts` | Extra scripts (before </body>) |

## Partials

### navbar.html
Navigation bar with logo, links, user menu, theme toggle.

Variables:
- `user` - Current user object (optional)
- `request` - Request object for active state

### footer.html
Simple footer with copyright and links.

### alert.html
Alert component for messages.

```html
{% include "partials/alert.html" %}
```

Variables:
- `type` - success, error, warning, info
- `message` - Alert text
- `dismissible` - Show close button (bool)

## JavaScript API

### Alerts

```javascript
Alerts.success('User created!');
Alerts.error('Something went wrong');
Alerts.warning('Are you sure?');
Alerts.info('Loading...');
```

### Theme

Theme is automatically persisted to localStorage.

## HTMX Integration

Pages use HTMX for dynamic updates:

```html
<div hx-get="/api/status" hx-trigger="load">
    Loading...
</div>
```

Error responses are automatically shown as alerts.
