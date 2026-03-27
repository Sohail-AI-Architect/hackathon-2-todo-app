#!/usr/bin/env python3
"""
Todo App Phase I - Console In-Memory Todo Manager

A minimal command-line Todo application with five CRUD operations
using Python standard library only.
"""

from typing import Dict, List, Optional


class TodoManager:
    """Manages in-memory tasks with CRUD operations."""

    def __init__(self):
        """Initialize TodoManager with empty task list and ID counter."""
        self.tasks: List[Dict] = []
        self.next_id: int = 1

    def add_task(self, title: str, description: str = "") -> str:
        """Add a new task with title and optional description.
        
        Args:
            title: Task title (required, 1-200 characters)
            description: Optional task description
            
        Returns:
            Success message with task ID or error message
        """
        # Validate title: non-empty after strip and length <= 200
        title = title.strip()
        if not title:
            return "❌ Error: Title cannot be empty"
        if len(title) > 200:
            return "❌ Error: Title must be 200 characters or less"
        
        # Create task dict
        task = {
            "id": self.next_id,
            "title": title,
            "description": description.strip() if description else "",
            "completed": False,
        }
        
        # Append to tasks and increment ID
        self.tasks.append(task)
        task_id = self.next_id
        self.next_id += 1
        
        return f"✅ Task added successfully: [{task_id}] {title}"

    def list_tasks(self) -> str:
        """List all tasks with ID, title, status, and description.
        
        Returns:
            Formatted string of all tasks or empty message
        """
        if not self.tasks:
            return "📋 No tasks yet. Add some!"
        
        lines = ["=== Your Tasks ===", ""]
        for task in self.tasks:
            status = "✅ Completed" if task["completed"] else "⭕ Pending"
            line = f"[{task['id']}] {task['title']} - {status}"
            lines.append(line)
            
            # Show description only if non-empty
            if task["description"]:
                lines.append(f"    Description: {task['description']}")
        
        return "\n".join(lines)

    def update_task(
        self, task_id: int, new_title: Optional[str] = None, new_desc: Optional[str] = None
    ) -> str:
        """Update title and/or description of an existing task.
        
        Args:
            task_id: ID of task to update
            new_title: New title (None = keep existing)
            new_desc: New description (None = keep existing)
            
        Returns:
            Success message or error message if task not found
        """
        task = self._find_task_by_id(task_id)
        if task is None:
            return f"❌ Error: Task ID {task_id} not found"
        
        # Update title only if provided and non-empty after strip
        if new_title is not None:
            stripped_title = new_title.strip()
            if stripped_title:
                if len(stripped_title) > 200:
                    return "❌ Error: Title must be 200 characters or less"
                task["title"] = stripped_title
            # If empty string provided, keep existing title (don't clear)
        
        # Update description only if provided
        if new_desc is not None:
            task["description"] = new_desc.strip() if new_desc else ""
        
        return f"✅ Task {task_id} updated successfully"

    def delete_task(self, task_id: int) -> str:
        """Delete a task by ID.
        
        Args:
            task_id: ID of task to delete
            
        Returns:
            Success message or error message if task not found
        """
        task = self._find_task_by_id(task_id)
        if task is None:
            return f"❌ Error: Task ID {task_id} not found"
        
        self.tasks.remove(task)
        return f"✅ Task {task_id} '{task['title']}' deleted"

    def toggle_complete(self, task_id: int) -> str:
        """Toggle task completion status.
        
        Args:
            task_id: ID of task to toggle
            
        Returns:
            Success message with new status or error message
        """
        task = self._find_task_by_id(task_id)
        if task is None:
            return f"❌ Error: Task ID {task_id} not found"
        
        task["completed"] = not task["completed"]
        status = "completed" if task["completed"] else "pending"
        return f"✅ Task {task_id} marked as {status}"

    def _find_task_by_id(self, task_id: int) -> Optional[Dict]:
        """Find a task by its ID.
        
        Args:
            task_id: ID of task to find
            
        Returns:
            Task dict if found, None otherwise
        """
        for task in self.tasks:
            if task["id"] == task_id:
                return task
        return None


def main():
    """Main program loop with numbered menu."""
    manager = TodoManager()
    
    print("=" * 30)
    print("       📋 Todo App")
    print("=" * 30)
    
    while True:
        print("\n1. Add Task")
        print("2. View Tasks")
        print("3. Update Task")
        print("4. Delete Task")
        print("5. Mark Complete/Incomplete")
        print("6. Exit")
        
        choice = input("\nChoose option: ").strip()
        
        if choice == "1":
            # Add Task
            title = input("Enter title: ").strip()
            description = input("Enter description (optional): ").strip()
            result = manager.add_task(title, description)
            print(result)
        
        elif choice == "2":
            # View Tasks
            result = manager.list_tasks()
            print(result)
        
        elif choice == "3":
            # Update Task
            try:
                task_id = int(input("Enter task ID: ").strip())
            except ValueError:
                print("❌ Error: Invalid ID. Please enter a number.")
                continue
            
            new_title = input("Enter new title (leave blank to keep): ").strip()
            new_desc = input("Enter new description (leave blank to keep): ").strip()
            
            # Convert empty strings to None to keep existing values
            title_arg = new_title if new_title else None
            desc_arg = new_desc if new_desc else None
            
            result = manager.update_task(task_id, title_arg, desc_arg)
            print(result)
        
        elif choice == "4":
            # Delete Task
            try:
                task_id = int(input("Enter task ID: ").strip())
            except ValueError:
                print("❌ Error: Invalid ID. Please enter a number.")
                continue
            
            result = manager.delete_task(task_id)
            print(result)
        
        elif choice == "5":
            # Toggle Status
            try:
                task_id = int(input("Enter task ID: ").strip())
            except ValueError:
                print("❌ Error: Invalid ID. Please enter a number.")
                continue
            
            result = manager.toggle_complete(task_id)
            print(result)
        
        elif choice == "6":
            # Exit
            print("\n👋 Goodbye!")
            break
        
        else:
            print("❌ Error: Invalid option. Please choose 1-6.")


if __name__ == "__main__":
    main()
