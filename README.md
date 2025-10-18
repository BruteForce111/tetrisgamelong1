# 📱 Subscription Tracker

A modern, sleek, and minimal subscription management application with both web and desktop interfaces.

## 🚀 Two Versions Available

### 🌐 Web Version (Recommended)
- Modern web interface accessible from any browser
- Responsive design that works on desktop and mobile
- Real-time updates and smooth interactions

### 🖥️ Desktop Version
- Native desktop application using tkinter
- Works offline without internet connection
- Traditional desktop app experience

## ✨ Features

**Modern UI Design**
- Clean, minimal interface with modern styling
- Color-coded urgency indicators for upcoming bills
- Responsive layout with smooth interactions

**Smart Analytics**
- Real-time monthly cost calculations
- Upcoming bill notifications
- Visual indicators for urgent payments

**Full Subscription Management**
- Add, edit, and delete subscriptions
- Support for Weekly, Monthly, and Yearly billing cycles
- Category organization (Entertainment, Productivity, etc.)
- Notes and additional details

**Data Persistence**
- Automatic saving to JSON format
- No external database required
- Easy data backup and restore

## 🛠️ Installation & Usage

### Web Version (Recommended)

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the web application**:
   ```bash
   python web_subscription_tracker.py
   ```

3. **Open your browser** and go to: `http://localhost:5000`

### Desktop Version

1. **Prerequisites**: Python 3.7 or higher
2. **No external dependencies required** - uses only Python standard library
3. **Run the desktop application**:
   ```bash
   python desktop_subscription_tracker.py
   ```

### Quick Start Script

For the web version, you can also use the convenient launcher:
```bash
python run_tracker.py
```
This will start the server and automatically open your browser.

## Usage

### Adding a Subscription
1. Click the "**+ Add Subscription**" button
2. Fill in the subscription details:
   - **Service Name**: Name of the service (e.g., "Netflix")
   - **Price**: Monthly cost in dollars
   - **Billing Cycle**: Weekly, Monthly, or Yearly
   - **Start Date**: When you started the subscription
   - **Category**: Choose from predefined categories
   - **Notes**: Additional information (optional)
3. Click "**Save**"

### Managing Subscriptions
- **View**: All subscriptions are displayed in a sortable table
- **Edit**: Double-click any subscription to edit it
- **Delete**: Right-click and select "Delete" to remove a subscription
- **Refresh**: Click the refresh button to update the display

### Understanding the Interface
- **Red text**: Bills due within 3 days (urgent)
- **Orange text**: Bills due within 7 days (warning)
- **Stats bar**: Shows total monthly cost and active subscriptions

## 📁 File Structure

```
web_subscription_tracker.py     # Web application (Flask)
desktop_subscription_tracker.py # Desktop application (tkinter)
subscription_tracker.py         # Original tkinter version
run_tracker.py                  # Web app launcher script
templates/
  └── index.html               # Web interface template
subscriptions.json              # Data storage (created automatically)
requirements.txt               # Python dependencies
README.md                      # This file
```

## 🎨 Screenshots

The application features:
- **Modern gradient background** with clean white cards
- **Color-coded urgency** (red for urgent, orange for warning)
- **Responsive design** that works on all screen sizes
- **Intuitive controls** with hover effects and smooth transitions

## Data Storage

Your subscription data is automatically saved to `subscriptions.json` in the same directory as the application. This file contains all your subscription information in a readable JSON format.

## Customization

The application uses a modern color scheme and can be easily customized by modifying the style configurations in the `setup_styles()` method.

## Troubleshooting

- **Date Format**: Use YYYY-MM-DD format for start dates (e.g., 2024-01-15)
- **Price Format**: Enter prices as numbers (e.g., 9.99 for $9.99)
- **Data Recovery**: If data is corrupted, delete `subscriptions.json` to start fresh

## License

This project is open source and available under the MIT License.