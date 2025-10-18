#!/usr/bin/env python3
"""
Modern Web-based Subscription Tracker
A sleek, minimal subscription management web application.
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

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

class SubscriptionManager:
    """Manager class for subscription operations."""
    
    def __init__(self):
        self.data_file = "subscriptions.json"
        self.subscriptions = self.load_data()
    
    def load_data(self) -> List[Subscription]:
        """Load subscription data from JSON file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    return [Subscription.from_dict(item) for item in data]
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Error loading data: {e}")
                return []
        return []
    
    def save_data(self):
        """Save subscription data to JSON file."""
        data = [sub.to_dict() for sub in self.subscriptions]
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def add_subscription(self, data: Dict) -> bool:
        """Add new subscription."""
        try:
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
            return True
        except Exception as e:
            print(f"Error adding subscription: {e}")
            return False
    
    def update_subscription(self, sub_id: str, data: Dict) -> bool:
        """Update existing subscription."""
        try:
            for i, sub in enumerate(self.subscriptions):
                if sub.id == sub_id:
                    self.subscriptions[i] = Subscription(
                        name=data['name'],
                        price=float(data['price']),
                        billing_cycle=data['billing_cycle'],
                        start_date=data['start_date'],
                        category=data['category'],
                        notes=data['notes']
                    )
                    self.subscriptions[i].id = sub_id  # Preserve original ID
                    self.save_data()
                    return True
            return False
        except Exception as e:
            print(f"Error updating subscription: {e}")
            return False
    
    def delete_subscription(self, sub_id: str) -> bool:
        """Delete subscription."""
        try:
            self.subscriptions = [s for s in self.subscriptions if s.id != sub_id]
            self.save_data()
            return True
        except Exception as e:
            print(f"Error deleting subscription: {e}")
            return False
    
    def get_subscription(self, sub_id: str) -> Optional[Subscription]:
        """Get subscription by ID."""
        for sub in self.subscriptions:
            if sub.id == sub_id:
                return sub
        return None
    
    def get_stats(self) -> Dict:
        """Get subscription statistics."""
        total_monthly = sum(sub.price for sub in self.subscriptions 
                           if sub.billing_cycle == "Monthly")
        total_yearly = sum(sub.price for sub in self.subscriptions 
                          if sub.billing_cycle == "Yearly")
        total_weekly = sum(sub.price for sub in self.subscriptions 
                          if sub.billing_cycle == "Weekly")
        
        # Convert to monthly equivalent
        monthly_equivalent = total_monthly + (total_yearly / 12) + (total_weekly * 4.33)
        
        upcoming_bills = len([s for s in self.subscriptions if s.get_days_until_billing() <= 7])
        
        return {
            'total_monthly_cost': round(monthly_equivalent, 2),
            'active_subscriptions': len(self.subscriptions),
            'upcoming_bills': upcoming_bills
        }

# Initialize subscription manager
sub_manager = SubscriptionManager()

@app.route('/')
def index():
    """Main page."""
    stats = sub_manager.get_stats()
    return render_template('index.html', stats=stats)

@app.route('/api/subscriptions')
def get_subscriptions():
    """Get all subscriptions as JSON."""
    subscriptions_data = []
    for sub in sub_manager.subscriptions:
        sub_data = sub.to_dict()
        sub_data['next_billing'] = sub.get_next_billing_date()
        sub_data['days_until_billing'] = sub.get_days_until_billing()
        subscriptions_data.append(sub_data)
    
    # Sort by days until billing
    subscriptions_data.sort(key=lambda x: x['days_until_billing'])
    return jsonify(subscriptions_data)

@app.route('/api/subscriptions', methods=['POST'])
def add_subscription():
    """Add new subscription."""
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['name', 'price', 'billing_cycle', 'start_date']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Validate price
    try:
        price = float(data['price'])
        if price < 0:
            return jsonify({'error': 'Price must be positive'}), 400
    except ValueError:
        return jsonify({'error': 'Invalid price format'}), 400
    
    # Validate date
    try:
        datetime.strptime(data['start_date'], '%Y-%m-%d')
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
    
    if sub_manager.add_subscription(data):
        return jsonify({'success': True})
    else:
        return jsonify({'error': 'Failed to add subscription'}), 500

@app.route('/api/subscriptions/<sub_id>', methods=['PUT'])
def update_subscription(sub_id):
    """Update subscription."""
    data = request.get_json()
    
    if sub_manager.update_subscription(sub_id, data):
        return jsonify({'success': True})
    else:
        return jsonify({'error': 'Subscription not found'}), 404

@app.route('/api/subscriptions/<sub_id>', methods=['DELETE'])
def delete_subscription(sub_id):
    """Delete subscription."""
    if sub_manager.delete_subscription(sub_id):
        return jsonify({'success': True})
    else:
        return jsonify({'error': 'Subscription not found'}), 404

@app.route('/api/stats')
def get_stats():
    """Get subscription statistics."""
    return jsonify(sub_manager.get_stats())

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)