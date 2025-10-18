#!/usr/bin/env python3
"""
Desktop Subscription Tracker
A native desktop application using tkinter with modern styling.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional

class Subscription:
    """Data model for a subscription."""
    
    def __init__(self, name: str, price: float, billing_cycle: str, 
                 start_date: str, category: str = "Other", notes: str = ""):
        self.name = name
        self.price = price
        self.billing_cycle = billing_cycle
        self.start_date = start_date
        self.category = category
        self.notes = notes
        self.id = f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    def to_dict(self) -> Dict:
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
        
        next_billing = start
        while next_billing <= now:
            next_billing += timedelta(days=days)
        
        return next_billing.strftime('%Y-%m-%d')
    
    def get_days_until_billing(self) -> int:
        next_billing = datetime.strptime(self.get_next_billing_date(), '%Y-%m-%d')
        now = datetime.now()
        return (next_billing - now).days

class ModernSubscriptionTracker:
    """Modern desktop subscription tracker with sleek UI."""
    
    def __init__(self):
        self.subscriptions: List[Subscription] = []
        self.data_file = "subscriptions.json"
        self.load_data()
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("📱 Subscription Tracker")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f2f5')
        
        # Configure modern styling
        self.setup_styles()
        
        # Create UI
        self.create_widgets()
        self.refresh_display()
    
    def setup_styles(self):
        """Configure modern styling."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Custom styles
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 20, 'bold'),
                       foreground='#2c3e50',
                       background='#f0f2f5')
        
        style.configure('Card.TFrame',
                       background='#ffffff',
                       relief='solid',
                       borderwidth=1)
        
        style.configure('Stats.TLabel',
                       font=('Segoe UI', 12, 'bold'),
                       foreground='#e74c3c',
                       background='#ffffff')
        
        style.configure('Modern.TButton',
                       font=('Segoe UI', 10, 'bold'),
                       padding=(15, 8))
        
        style.configure('Add.TButton',
                       font=('Segoe UI', 11, 'bold'),
                       padding=(20, 10))
    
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
        
        # Control buttons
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
        
        # Subscriptions list
        list_frame = ttk.LabelFrame(main_frame, text="Your Subscriptions", 
                                   padding="10", style='Card.TFrame')
        list_frame.pack(fill='both', expand=True)
        
        # Treeview
        columns = ('Name', 'Price', 'Cycle', 'Next Billing', 'Days Left', 'Category')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Bind events
        self.tree.bind('<Double-1>', self.edit_subscription)
        self.tree.bind('<Button-3>', self.show_context_menu)
        
        # Context menu
        self.create_context_menu()
    
    def create_stats_frame(self, parent):
        """Create statistics display."""
        stats_frame = ttk.Frame(parent, style='Card.TFrame')
        stats_frame.pack(fill='x', pady=(0, 20))
        
        # Calculate stats
        total_monthly = sum(sub.price for sub in self.subscriptions 
                           if sub.billing_cycle == "Monthly")
        total_yearly = sum(sub.price for sub in self.subscriptions 
                          if sub.billing_cycle == "Yearly")
        total_weekly = sum(sub.price for sub in self.subscriptions 
                          if sub.billing_cycle == "Weekly")
        
        monthly_equivalent = total_monthly + (total_yearly / 12) + (total_weekly * 4.33)
        upcoming_bills = len([s for s in self.subscriptions if s.get_days_until_billing() <= 7])
        
        # Stats display
        stats_text = f"💰 Monthly Cost: ${monthly_equivalent:.2f} | " \
                    f"📊 Active: {len(self.subscriptions)} | " \
                    f"⚠️  Upcoming: {upcoming_bills}"
        
        stats_label = ttk.Label(stats_frame, text=stats_text, style='Stats.TLabel')
        stats_label.pack(pady=15)
    
    def create_context_menu(self):
        """Create right-click context menu."""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Edit", command=self.edit_subscription)
        self.context_menu.add_command(label="Delete", command=self.delete_subscription)
    
    def show_context_menu(self, event):
        """Show context menu on right-click."""
        item = self.tree.selection()[0] if self.tree.selection() else None
        if item:
            self.context_menu.post(event.x_root, event.y_root)
    
    def add_subscription_dialog(self):
        """Show add subscription dialog."""
        dialog = SubscriptionDialog(self.root, "Add Subscription")
        if dialog.result:
            self.add_subscription(dialog.result)
    
    def edit_subscription(self, event=None):
        """Edit selected subscription."""
        selection = self.tree.selection()
        if not selection:
            return
        
        item = selection[0]
        subscription_name = self.tree.item(item)['values'][0]
        
        # Find subscription
        subscription = None
        for sub in self.subscriptions:
            if sub.name == subscription_name:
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
                              f"Delete '{subscription_name}'?"):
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
        """Refresh the display."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Sort by days until billing
        sorted_subs = sorted(self.subscriptions, key=lambda x: x.get_days_until_billing())
        
        # Add subscriptions
        for sub in sorted_subs:
            days_left = sub.get_days_until_billing()
            next_billing = sub.get_next_billing_date()
            
            # Color coding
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
        
        # Configure colors
        self.tree.tag_configure('urgent', foreground='#e74c3c')
        self.tree.tag_configure('warning', foreground='#f39c12')
        
        # Update stats
        self.create_stats_frame(self.root.winfo_children()[0])
    
    def load_data(self):
        """Load data from JSON file."""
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
        """Save data to JSON file."""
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
        
        # Create dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x400")
        self.dialog.configure(bg='#f0f2f5')
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center dialog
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
        
        # Configure grid
        fields_frame.columnconfigure(1, weight=1)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=(20, 0))
        
        ttk.Button(button_frame, text="Cancel", 
                  command=self.dialog.destroy).pack(side='right', padx=(10, 0))
        ttk.Button(button_frame, text="Save", 
                  command=self.save_and_close).pack(side='right')
        
        name_entry.focus()
    
    def save_and_close(self):
        """Save and close dialog."""
        try:
            if not self.name_var.get().strip():
                messagebox.showerror("Error", "Service name is required!")
                return
            
            if not self.price_var.get().strip():
                messagebox.showerror("Error", "Price is required!")
                return
            
            try:
                price = float(self.price_var.get())
                if price < 0:
                    raise ValueError("Price must be positive")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid price!")
                return
            
            try:
                datetime.strptime(self.date_var.get(), '%Y-%m-%d')
            except ValueError:
                messagebox.showerror("Error", "Please enter date in YYYY-MM-DD format!")
                return
            
            # Get notes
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
    """Main function."""
    app = ModernSubscriptionTracker()
    app.run()

if __name__ == "__main__":
    main()