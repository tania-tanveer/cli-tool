# task_manager.py
import json
import os
import sys
import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('task_manager.log'),
        logging.StreamHandler()
    ]
)

class TaskManager:
    def __init__(self, filename='tasks.json', session=None):
        if session:
            base, ext = os.path.splitext(filename)
            self.filename = f"{base}_{session}{ext}"
        else:
            self.filename = filename
        self.tasks = self.load_tasks()
    
    def load_tasks(self):
        """Load tasks from JSON file"""
        logging.info(f"Loading tasks from {self.filename}")
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    tasks = json.load(f)
                    logging.info(f"Loaded {len(tasks)} tasks")
                    return tasks
            except json.JSONDecodeError:
                logging.warning(f"Invalid JSON in {self.filename}, returning empty list")
                return []
        logging.info("No tasks file found, returning empty list")
        return []
    
    def save_tasks(self):
        """Save tasks to JSON file"""
        logging.info(f"Saving {len(self.tasks)} tasks to {self.filename}")
        with open(self.filename, 'w') as f:
            json.dump(self.tasks, f, indent=2)
        logging.info(f"Tasks saved successfully")
    
    def add_task(self, title, description=''):
        """Add a new task"""
        logging.info(f"Adding task: {title}")
        task = {
            'id': len(self.tasks) + 1 if self.tasks else 1,
            'title': title,
            'description': description,
            'done': False,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        self.tasks.append(task)
        self.save_tasks()
        logging.info(f"Task added successfully with ID: {task['id']}")
        return task
    
    def mark_done(self, task_id):
        """Mark a task as done"""
        logging.info(f"Marking task {task_id} as done")
        for task in self.tasks:
            if task['id'] == task_id:
                task['done'] = True
                task['completed_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                self.save_tasks()
                logging.info(f"Task {task_id} marked as done successfully")
                return True
        logging.warning(f"Task {task_id} not found")
        return False
    
    def delete_task(self, task_id):
        """Delete a task"""
        logging.info(f"Deleting task {task_id}")
        initial_length = len(self.tasks)
        self.tasks = [task for task in self.tasks if task['id'] != task_id]
        if len(self.tasks) < initial_length:
            self.save_tasks()
            logging.info(f"Task {task_id} deleted successfully")
            return True
        logging.warning(f"Task {task_id} not found for deletion")
        return False
    
    def get_active_tasks(self):
        """Get all active (not done) tasks"""
        return [task for task in self.tasks if not task['done']]
    
    def get_completed_tasks(self):
        """Get all completed tasks"""
        return [task for task in self.tasks if task['done']]
    
    def get_all_tasks(self):
        """Get all tasks"""
        return self.tasks


# ============================================================================
# CLI VERSION
# ============================================================================

def print_tasks(tasks, title="Tasks"):
    """Pretty print tasks"""
    if not tasks:
        print(f"\n📋 {title}: No tasks found")
        return
    
    print(f"\n📋 {title}:")
    print("-" * 80)
    for task in tasks:
        status = "✅" if task['done'] else "⬜"
        print(f"{status} ID: {task['id']} | {task['title']}")
        if task['description']:
            print(f"   Description: {task['description']}")
        print(f"   Created: {task['created_at']}")
        if task.get('completed_at'):
            print(f"   Completed: {task['completed_at']}")
        print("-" * 80)

def parse_args():
    args = sys.argv[1:]
    mode = None
    session = None
    i = 0
    while i < len(args):
        if args[i] == '--cli':
            mode = 'cli'
        elif args[i] == '--gui':
            mode = 'gui'
        elif args[i] == '--session' and i + 1 < len(args):
            session = args[i + 1]
            i += 1
        i += 1
    return mode, session

def run_cli(session=None):
    """Run the CLI version"""
    logging.info(f"Starting CLI mode" + (f" with session: {session}" if session else ""))
    tm = TaskManager(session=session)
    
    while True:
        print("\n" + "="*80)
        print("📝 TASK MANAGER CLI")
        print("="*80)
        print("\n1. Add Task")
        print("2. View Active Tasks")
        print("3. View All Tasks")
        print("4. Mark Task as Done")
        print("5. Delete Task")
        print("6. Exit")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == '1':
            title = input("\nEnter task title: ").strip()
            if not title:
                print("❌ Task title cannot be empty!")
                continue
            description = input("Enter task description (optional): ").strip()
            task = tm.add_task(title, description)
            print(f"\n✅ Task added successfully! (ID: {task['id']})")
        
        elif choice == '2':
            active_tasks = tm.get_active_tasks()
            print_tasks(active_tasks, "Active Tasks")
        
        elif choice == '3':
            all_tasks = tm.get_all_tasks()
            print_tasks(all_tasks, "All Tasks")
        
        elif choice == '4':
            active_tasks = tm.get_active_tasks()
            if not active_tasks:
                print("\n❌ No active tasks to mark as done!")
                continue
            
            print_tasks(active_tasks, "Active Tasks")
            try:
                task_id = int(input("\nEnter task ID to mark as done: "))
                if tm.mark_done(task_id):
                    print(f"\n✅ Task {task_id} marked as done!")
                else:
                    print(f"\n❌ Task {task_id} not found!")
            except ValueError:
                print("\n❌ Invalid task ID!")
        
        elif choice == '5':
            all_tasks = tm.get_all_tasks()
            if not all_tasks:
                print("\n❌ No tasks to delete!")
                continue
            
            print_tasks(all_tasks, "All Tasks")
            try:
                task_id = int(input("\nEnter task ID to delete: "))
                confirm = input(f"Are you sure you want to delete task {task_id}? (y/n): ").lower()
                if confirm == 'y':
                    if tm.delete_task(task_id):
                        print(f"\n✅ Task {task_id} deleted successfully!")
                    else:
                        print(f"\n❌ Task {task_id} not found!")
                else:
                    print("\n❌ Deletion cancelled!")
            except ValueError:
                print("\n❌ Invalid task ID!")
        
        elif choice == '6':
            print("\n👋 Thank you for using Task Manager! Goodbye!\n")
            break
        
        else:
            print("\n❌ Invalid choice! Please enter a number between 1 and 6.")


# ============================================================================
# GUI VERSION
# ============================================================================

def run_gui(session=None):
    """Run the GUI version"""
    logging.info(f"Starting GUI mode" + (f" with session: {session}" if session else ""))
    try:
        import tkinter as tk
        from tkinter import ttk, messagebox, scrolledtext
    except ImportError:
        print("❌ Tkinter is not installed. Please install it or use CLI mode.")
        print("Run with: python task_manager.py --cli")
        sys.exit(1)
    
    class TaskManagerGUI:
        def __init__(self, root, session=None):
            self.root = root
            self.root.title("📝 Task Manager")
            self.root.geometry("900x600")
            self.root.configure(bg='#f0f0f0')
            
            self.tm = TaskManager(session=session)
            
            self.setup_ui()
            self.refresh_task_list()
        
        def setup_ui(self):
            """Setup the user interface"""
            # Title
            title_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
            title_frame.pack(fill='x')
            title_frame.pack_propagate(False)
            
            title_label = tk.Label(
                title_frame, 
                text="📝 Task Manager", 
                font=('Arial', 20, 'bold'),
                bg='#2c3e50',
                fg='white'
            )
            title_label.pack(pady=15)
            
            # Main container
            main_container = tk.Frame(self.root, bg='#f0f0f0')
            main_container.pack(fill='both', expand=True, padx=20, pady=20)
            
            # Left panel - Add task
            left_panel = tk.LabelFrame(
                main_container, 
                text="Add New Task",
                font=('Arial', 12, 'bold'),
                bg='white',
                padx=15,
                pady=15
            )
            left_panel.pack(side='left', fill='both', expand=True, padx=(0, 10))
            
            # Task title
            tk.Label(left_panel, text="Title:", font=('Arial', 10), bg='white').pack(anchor='w')
            self.title_entry = tk.Entry(left_panel, font=('Arial', 11), width=30)
            self.title_entry.pack(fill='x', pady=(0, 10))
            
            # Task description
            tk.Label(left_panel, text="Description:", font=('Arial', 10), bg='white').pack(anchor='w')
            self.desc_text = scrolledtext.ScrolledText(
                left_panel, 
                height=8, 
                font=('Arial', 10),
                wrap=tk.WORD
            )
            self.desc_text.pack(fill='both', expand=True, pady=(0, 10))
            
            # Add button
            add_btn = tk.Button(
                left_panel,
                text="➕ Add Task",
                command=self.add_task,
                font=('Arial', 11, 'bold'),
                bg='#27ae60',
                fg='white',
                cursor='hand2',
                relief='flat',
                padx=20,
                pady=10
            )
            add_btn.pack(fill='x')
            
            # Right panel - Task list
            right_panel = tk.LabelFrame(
                main_container,
                text="Tasks",
                font=('Arial', 12, 'bold'),
                bg='white',
                padx=15,
                pady=15
            )
            right_panel.pack(side='right', fill='both', expand=True)
            
            # Filter options
            filter_frame = tk.Frame(right_panel, bg='white')
            filter_frame.pack(fill='x', pady=(0, 10))
            
            self.filter_var = tk.StringVar(value="active")
            
            tk.Radiobutton(
                filter_frame,
                text="Active Tasks",
                variable=self.filter_var,
                value="active",
                command=self.refresh_task_list,
                font=('Arial', 10),
                bg='white'
            ).pack(side='left', padx=5)
            
            tk.Radiobutton(
                filter_frame,
                text="Completed Tasks",
                variable=self.filter_var,
                value="completed",
                command=self.refresh_task_list,
                font=('Arial', 10),
                bg='white'
            ).pack(side='left', padx=5)
            
            tk.Radiobutton(
                filter_frame,
                text="All Tasks",
                variable=self.filter_var,
                value="all",
                command=self.refresh_task_list,
                font=('Arial', 10),
                bg='white'
            ).pack(side='left', padx=5)
            
            # Task list with scrollbar
            list_frame = tk.Frame(right_panel, bg='white')
            list_frame.pack(fill='both', expand=True)
            
            scrollbar = tk.Scrollbar(list_frame)
            scrollbar.pack(side='right', fill='y')
            
            self.task_listbox = tk.Listbox(
                list_frame,
                font=('Arial', 10),
                yscrollcommand=scrollbar.set,
                selectmode=tk.SINGLE,
                activestyle='none',
                relief='flat',
                borderwidth=1
            )
            self.task_listbox.pack(side='left', fill='both', expand=True)
            scrollbar.config(command=self.task_listbox.yview)
            
            # Bind selection event
            self.task_listbox.bind('<<ListboxSelect>>', self.on_task_select)
            
            # Action buttons
            button_frame = tk.Frame(right_panel, bg='white')
            button_frame.pack(fill='x', pady=(10, 0))
            
            self.mark_done_btn = tk.Button(
                button_frame,
                text="✅ Mark Done",
                command=self.mark_task_done,
                font=('Arial', 10),
                bg='#3498db',
                fg='white',
                cursor='hand2',
                relief='flat',
                padx=15,
                pady=8,
                state='disabled'
            )
            self.mark_done_btn.pack(side='left', padx=5)
            
            self.delete_btn = tk.Button(
                button_frame,
                text="🗑️ Delete",
                command=self.delete_task,
                font=('Arial', 10),
                bg='#e74c3c',
                fg='white',
                cursor='hand2',
                relief='flat',
                padx=15,
                pady=8,
                state='disabled'
            )
            self.delete_btn.pack(side='left', padx=5)
        
        def add_task(self):
            """Add a new task"""
            title = self.title_entry.get().strip()
            if not title:
                logging.warning("Attempted to add task with empty title")
                messagebox.showwarning("Warning", "Please enter a task title!")
                return
            
            logging.info(f"Adding GUI task: {title}")
            description = self.desc_text.get("1.0", tk.END).strip()
            
            self.tm.add_task(title, description)
            
            # Clear inputs
            self.title_entry.delete(0, tk.END)
            self.desc_text.delete("1.0", tk.END)
            
            self.refresh_task_list()
            messagebox.showinfo("Success", "Task added successfully!")
        
        def refresh_task_list(self):
            """Refresh the task list based on filter"""
            self.task_listbox.delete(0, tk.END)
            
            filter_type = self.filter_var.get()
            
            if filter_type == "active":
                tasks = self.tm.get_active_tasks()
            elif filter_type == "completed":
                tasks = self.tm.get_completed_tasks()
            else:
                tasks = self.tm.get_all_tasks()
            
            for task in tasks:
                status = "✅" if task['done'] else "⬜"
                display_text = f"{status} [{task['id']}] {task['title']}"
                self.task_listbox.insert(tk.END, display_text)
        
        def on_task_select(self, event):
            """Handle task selection"""
            selection = self.task_listbox.curselection()
            if selection:
                self.mark_done_btn.config(state='normal')
                self.delete_btn.config(state='normal')
            else:
                self.mark_done_btn.config(state='disabled')
                self.delete_btn.config(state='disabled')
        
        def get_selected_task_id(self):
            """Get the ID of the selected task"""
            selection = self.task_listbox.curselection()
            if not selection:
                return None
            
            selected_text = self.task_listbox.get(selection[0])
            # Extract ID from the format: "✅ [ID] Title"
            task_id = int(selected_text.split('[')[1].split(']')[0])
            return task_id
        
        def mark_task_done(self):
            """Mark selected task as done"""
            task_id = self.get_selected_task_id()
            if task_id is None:
                logging.warning("Attempted to mark done without selecting a task")
                return
            
            logging.info(f"GUI marking task {task_id} as done")
            for task in self.tm.tasks:
                if task['id'] == task_id:
                    if task['done']:
                        messagebox.showinfo("Info", "Task is already completed!")
                        return
                    
                    self.tm.mark_done(task_id)
                    self.refresh_task_list()
                    logging.info(f"Task {task_id} marked done via GUI")
                    messagebox.showinfo("Success", "Task marked as done!")
                    break
        
        def delete_task(self):
            """Delete selected task"""
            task_id = self.get_selected_task_id()
            if task_id is None:
                logging.warning("Attempted to delete without selecting a task")
                return
            
            logging.info(f"GUI deleting task {task_id}")
            result = messagebox.askyesno(
                "Confirm Delete",
                f"Are you sure you want to delete task {task_id}?"
            )
            
            if result:
                self.tm.delete_task(task_id)
                self.refresh_task_list()
                logging.info(f"Task {task_id} deleted via GUI")
                messagebox.showinfo("Success", "Task deleted successfully!")
    
    root = tk.Tk()
    app = TaskManagerGUI(root, session=session)
    root.mainloop()


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Main entry point - runs GUI mode only"""
    logging.info("Starting Task Manager application")
    mode, session = parse_args()
    
    if mode == 'cli':
        run_cli(session=session)
    else:
        run_gui(session=session)

if __name__ == "__main__":
    main()               