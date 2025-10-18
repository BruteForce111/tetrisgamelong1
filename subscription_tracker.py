#!/usr/bin/env python3
"""
Modern Subscription Tracker
A sleek, minimal subscription management application with a user-friendly UI.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import calendar

class Subscription:
    """Data model for a subscription."""
    
    def __init__(self, name: str, price: float, billing_cycle: str, 
                 start_date: str, category: str = "Other", notes: str = ""):
        self.name = name
        self.price = price
        self.billing_cycle = billing_cycle  # "Monthly", "Yearly", "Weekly"
        self.start_date = start_date
        self.category = category
        self.notes = notes
        self.id = f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    def to_dict(self) -> Dict:
        """Convert subscription to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'name': self.name,
            'price': self.price,
            'billing_cycle': self.billing_cycle,
            'start_date': self.start_date,
            'category': self.category,
            'notes': self.notes
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Subscription':
        """Create subscription from dictionary."""
        sub = cls(
            name=data['name'],
            price=data['price'],
            billing_cycle=data['billing_cycle'],
            start_date=data['start_date'],
            category=data.get('category', 'Other'),
            notes=data.get('notes', '')
        )
        sub.id = data['id']
        return sub
    
    def get_next_billing_date(self) -> str:
        """Calculate next billing date."""
        start = datetime.strptime(self.start_date, '%Y-%m-%d')
        now = datetime.now()
        
        if self.billing_cycle == "Weekly":
            days = 7
        elif self.billing_cycle == "Monthly":
            days = 30
        elif self.billing_cycle == "Yearly":
            days = 365
        else:
            days = 30
        
        # Calculate next billing date
        next_billing = start
        while next_billing <= now:
            next_billing += timedelta(days=days)
        
        return next_billing.strftime('%Y-%m-%d')
    
    def get_days_until_billing(self) -> int:
        """Get days until next billing."""
        next_billing = datetime.strptime(self.get_next_billing_date(), '%Y-%m-%d')
        now = datetime.now()
        return (next_billing - now).days

class SubscriptionTracker:
    """Main application class for the subscription tracker."""
    
    def __init__(self):
        self.subscriptions: List[Subscription] = []
        self.data_file = "subscriptions.json"
        self.load_data()
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("Subscription Tracker")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f8f9fa')
        
        # Configure style
        self.setup_styles()
        
        # Create UI
        self.create_widgets()
        self.refresh_display()
    
    def setup_styles(self):
        """Configure modern styling for the application."""
        style = ttk.Style()
        
        # Configure theme
        style.theme_use('clam')
        
        # Configure colors
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 24, 'bold'),
                       foreground='#2c3e50',
                       background='#f8f9fa')
        
        style.configure('Header.TLabel',
                       font=('Segoe UI', 12, 'bold'),
                       foreground='#34495e',
                       background='#f8f9fa')
        
        style.configure('Card.TFrame',
                       background='#ffffff',
                       relief='solid',
                       borderwidth=1)
        
        style.configure('Card.TLabel',
                       font=('Segoe UI', 10),
                       foreground='#2c3e50',
                       background='#ffffff')
        
        style.configure('Price.TLabel',
                       font=('Segoe UI', 14, 'bold'),
                       foreground='#e74c3c',
                       background='#ffffff')
        
        style.configure('Modern.TButton',
                       font=('Segoe UI', 10, 'bold'),
                       padding=(20, 10))
        
        style.configure('Add.TButton',
                       font=('Segoe UI', 12, 'bold'),
                       padding=(30, 15))
    
    def create_widgets(self):
        """Create the main UI widgets."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="📱 Subscription Tracker", 
                               style='Title.TLabel')
        title_label.pack(pady=(0, 20))
        
        # Stats frame
        self.create_stats_frame(main_frame)
        
        # Control buttons frame
        controls_frame = ttk.Frame(main_frame)
        controls_frame.pack(fill='x', pady=(0, 20))
        
        add_button = ttk.Button(controls_frame, text="+ Add Subscription",
                               command=self.add_subscription_dialog,
                               style='Add.TButton')
        add_button.pack(side='left')
        
        refresh_button = ttk.Button(controls_frame, text="🔄 Refresh",
                                  command=self.refresh_display,
                                  style='Modern.TButton')
        refresh_button.pack(side='right')
        
        # Subscriptions list frame
        list_frame = ttk.LabelFrame(main_frame, text="Your Subscriptions", 
                                   padding="10", style='Card.TFrame')
        list_frame.pack(fill='both', expand=True)
        
        # Create treeview for subscriptions
        columns = ('Name', 'Price', 'Cycle', 'Next Billing', 'Days Left', 'Category')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        self.tree.heading('Name', text='Service Name')
        self.tree.heading('Price', text='Price')
        self.tree.heading('Cycle', text='Billing Cycle')
        self.tree.heading('Next Billing', text='Next Billing')
        self.tree.heading('Days Left', text='Days Left')
        self.tree.heading('Category', text='Category')
        
        # Configure column widths
        self.tree.column('Name', width=200)
        self.tree.column('Price', width=100)
        self.tree.column('Cycle', width=100)
        self.tree.column('Next Billing', width=120)
        self.tree.column('Days Left', width=100)
        self.tree.column('Category', width=120)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview and scrollbar
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Bind double-click event
        self.tree.bind('<Double-1>', self.edit_subscription)
        
        # Context menu
        self.create_context_menu()
    
    def create_stats_frame(self, parent):
        """Create statistics display frame."""
        stats_frame = ttk.Frame(parent, style='Card.TFrame')
        stats_frame.pack(fill='x', pady=(0, 20))
        
        # Calculate stats
        total_monthly = sum(sub.price for sub in self.subscriptions 
                           if sub.billing_cycle == "Monthly")
        total_yearly = sum(sub.price for sub in self.subscriptions 
                          if sub.billing_cycle == "Yearly")
        total_weekly = sum(sub.price for sub in self.subscriptions 
                          if sub.billing_cycle == "Weekly")
        
        # Convert to monthly equivalent
        monthly_equivalent = total_monthly + (total_yearly / 12) + (total_weekly * 4.33)
        
        # Stats labels
        stats_text = f"Total Monthly Cost: ${monthly_equivalent:.2f} | " \
                    f"Active Subscriptions: {len(self.subscriptions)} | " \
                    f"Upcoming Bills: {len([s for s in self.subscriptions if s.get_days_until_billing() <= 7])}"
        
        stats_label = ttk.Label(stats_frame, text=stats_text, style='Header.TLabel')
        stats_label.pack(pady=10)
    
    def create_context_menu(self):
        """Create right-click context menu."""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Edit", command=self.edit_subscription)
        self.context_menu.add_command(label="Delete", command=self.delete_subscription)
        
        self.tree.bind('<Button-3>', self.show_context_menu)
    
    def show_context_menu(self, event):
        """Show context menu on right-click."""
        item = self.tree.selection()[0] if self.tree.selection() else None
        if item:
            self.context_menu.post(event.x_root, event.y_root)
    
    def add_subscription_dialog(self):
        """Show dialog to add new subscription."""
        dialog = SubscriptionDialog(self.root, "Add Subscription")
        if dialog.result:
            self.add_subscription(dialog.result)
    
    def edit_subscription(self, event=None):
        """Edit selected subscription."""
        selection = self.tree.selection()
        if not selection:
            return
        
        item = selection[0]
        subscription_id = self.tree.item(item)['values'][0]  # Using name as identifier
        
        # Find subscription
        subscription = None
        for sub in self.subscriptions:
            if sub.name == subscription_id:
                subscription = sub
                break
        
        if subscription:
            dialog = SubscriptionDialog(self.root, "Edit Subscription", subscription)
            if dialog.result:
                self.update_subscription(subscription, dialog.result)
    
    def delete_subscription(self):
        """Delete selected subscription."""
        selection = self.tree.selection()
        if not selection:
            return
        
        item = selection[0]
        subscription_name = self.tree.item(item)['values'][0]
        
        if messagebox.askyesno("Confirm Delete", 
                              f"Are you sure you want to delete '{subscription_name}'?"):
            self.subscriptions = [s for s in self.subscriptions if s.name != subscription_name]
            self.save_data()
            self.refresh_display()
    
    def add_subscription(self, data):
        """Add new subscription."""
        subscription = Subscription(
            name=data['name'],
            price=float(data['price']),
            billing_cycle=data['billing_cycle'],
            start_date=data['start_date'],
            category=data['category'],
            notes=data['notes']
        )
        self.subscriptions.append(subscription)
        self.save_data()
        self.refresh_display()
    
    def update_subscription(self, old_subscription, data):
        """Update existing subscription."""
        old_subscription.name = data['name']
        old_subscription.price = float(data['price'])
        old_subscription.billing_cycle = data['billing_cycle']
        old_subscription.start_date = data['start_date']
        old_subscription.category = data['category']
        old_subscription.notes = data['notes']
        
        self.save_data()
        self.refresh_display()
    
    def refresh_display(self):
        """Refresh the subscriptions display."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Sort subscriptions by days until billing
        sorted_subs = sorted(self.subscriptions, key=lambda x: x.get_days_until_billing())
        
        # Add subscriptions to tree
        for sub in sorted_subs:
            days_left = sub.get_days_until_billing()
            next_billing = sub.get_next_billing_date()
            
            # Color coding based on urgency
            tags = []
            if days_left <= 3:
                tags.append('urgent')
            elif days_left <= 7:
                tags.append('warning')
            
            self.tree.insert('', 'end', values=(
                sub.name,
                f"${sub.price:.2f}",
                sub.billing_cycle,
                next_billing,
                f"{days_left} days",
                sub.category
            ), tags=tags)
        
        # Configure tag colors
        self.tree.tag_configure('urgent', foreground='#e74c3c')
        self.tree.tag_configure('warning', foreground='#f39c12')
        
        # Update stats
        self.create_stats_frame(self.root.winfo_children()[0])
    
    def load_data(self):
        """Load subscription data from JSON file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.subscriptions = [Subscription.from_dict(item) for item in data]
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Error loading data: {e}")
                self.subscriptions = []
        else:
            self.subscriptions = []
    
    def save_data(self):
        """Save subscription data to JSON file."""
        data = [sub.to_dict() for sub in self.subscriptions]
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def run(self):
        """Start the application."""
        self.root.mainloop()

class SubscriptionDialog:
    """Dialog for adding/editing subscriptions."""
    
    def __init__(self, parent, title, subscription=None):
        self.result = None
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x400")
        self.dialog.configure(bg='#f8f9fa')
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        self.create_widgets(subscription)
    
    def create_widgets(self, subscription):
        """Create dialog widgets."""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="Subscription Details", 
                               font=('Segoe UI', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # Form fields
        fields_frame = ttk.Frame(main_frame)
        fields_frame.pack(fill='both', expand=True)
        
        # Service name
        ttk.Label(fields_frame, text="Service Name:").grid(row=0, column=0, sticky='w', pady=5)
        self.name_var = tk.StringVar(value=subscription.name if subscription else "")
        name_entry = ttk.Entry(fields_frame, textvariable=self.name_var, width=30)
        name_entry.grid(row=0, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Price
        ttk.Label(fields_frame, text="Price ($):").grid(row=1, column=0, sticky='w', pady=5)
        self.price_var = tk.StringVar(value=str(subscription.price) if subscription else "")
        price_entry = ttk.Entry(fields_frame, textvariable=self.price_var, width=30)
        price_entry.grid(row=1, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Billing cycle
        ttk.Label(fields_frame, text="Billing Cycle:").grid(row=2, column=0, sticky='w', pady=5)
        self.cycle_var = tk.StringVar(value=subscription.billing_cycle if subscription else "Monthly")
        cycle_combo = ttk.Combobox(fields_frame, textvariable=self.cycle_var, 
                                  values=["Weekly", "Monthly", "Yearly"], width=27)
        cycle_combo.grid(row=2, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Start date
        ttk.Label(fields_frame, text="Start Date:").grid(row=3, column=0, sticky='w', pady=5)
        self.date_var = tk.StringVar(value=subscription.start_date if subscription else 
                                   datetime.now().strftime('%Y-%m-%d'))
        date_entry = ttk.Entry(fields_frame, textvariable=self.date_var, width=30)
        date_entry.grid(row=3, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Category
        ttk.Label(fields_frame, text="Category:").grid(row=4, column=0, sticky='w', pady=5)
        self.category_var = tk.StringVar(value=subscription.category if subscription else "Other")
        category_combo = ttk.Combobox(fields_frame, textvariable=self.category_var,
                                     values=["Entertainment", "Productivity", "Cloud Storage", 
                                            "Music", "Video", "Gaming", "News", "Other"], width=27)
        category_combo.grid(row=4, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Notes
        ttk.Label(fields_frame, text="Notes:").grid(row=5, column=0, sticky='nw', pady=5)
        self.notes_var = tk.StringVar(value=subscription.notes if subscription else "")
        notes_text = tk.Text(fields_frame, height=3, width=30)
        notes_text.grid(row=5, column=1, sticky='ew', pady=5, padx=(10, 0))
        notes_text.insert('1.0', self.notes_var.get())
        
        # Configure grid weights
        fields_frame.columnconfigure(1, weight=1)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=(20, 0))
        
        ttk.Button(button_frame, text="Cancel", 
                  command=self.dialog.destroy).pack(side='right', padx=(10, 0))
        ttk.Button(button_frame, text="Save", 
                  command=self.save_and_close).pack(side='right')
        
        # Focus on name entry
        name_entry.focus()
    
    def save_and_close(self):
        """Save subscription data and close dialog."""
        try:
            # Validate required fields
            if not self.name_var.get().strip():
                messagebox.showerror("Error", "Service name is required!")
                return
            
            if not self.price_var.get().strip():
                messagebox.showerror("Error", "Price is required!")
                return
            
            # Validate price
            try:
                price = float(self.price_var.get())
                if price < 0:
                    raise ValueError("Price must be positive")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid price!")
                return
            
            # Validate date
            try:
                datetime.strptime(self.date_var.get(), '%Y-%m-%d')
            except ValueError:
                messagebox.showerror("Error", "Please enter date in YYYY-MM-DD format!")
                return
            
            # Get notes from text widget
            notes_text = self.dialog.winfo_children()[0].winfo_children()[5].winfo_children()[1]
            notes = notes_text.get('1.0', 'end-1c')
            
            self.result = {
                'name': self.name_var.get().strip(),
                'price': self.price_var.get().strip(),
                'billing_cycle': self.cycle_var.get(),
                'start_date': self.date_var.get(),
                'category': self.category_var.get(),
                'notes': notes.strip()
            }
            
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")

def main():
    """Main function to run the application."""
    app = SubscriptionTracker()
    app.run()

if __name__ == "__main__":
    main()