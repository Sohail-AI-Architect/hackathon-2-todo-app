"""Add conversation and message tables

Revision ID: 003_add_conversation_message
Revises: phase-ii-task-crud-auth
Create Date: 2026-03-23

"""
from alembic import op
import sqlalchemy as sa
import sqlmodel

# revision identifiers
revision = '003_add_conversation_message'
down_revision = None  # First migration for Phase III
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Create conversation and message tables with all required indexes.
    
    This migration adds support for Phase III AI Chatbot conversation management.
    """
    # Create conversation table
    op.create_table(
        'conversation',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create index for user_id lookup (required for filtering conversations by user)
    op.create_index(
        'idx_conversation_user_id',
        'conversation',
        ['user_id'],
        unique=False
    )

    # Create message table
    op.create_table(
        'message',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('conversation_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('role', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversation.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create index for conversation_id lookup (required for history retrieval)
    op.create_index(
        'idx_message_conversation_id',
        'message',
        ['conversation_id'],
        unique=False
    )
    
    # Create index for created_at (required for chronological ordering)
    op.create_index(
        'idx_message_created_at',
        'message',
        ['created_at'],
        unique=False
    )
    
    # Create composite index (optimal for history queries - conversation + chronological)
    op.create_index(
        'idx_message_conv_created',
        'message',
        ['conversation_id', 'created_at'],
        unique=False
    )


def downgrade() -> None:
    """
    Drop message and conversation tables.
    
    This is a safe downgrade that removes all Phase III conversation data.
    CASCADE on foreign keys ensures messages are dropped with conversations.
    """
    # Drop indexes first (in reverse order of creation)
    op.drop_index('idx_message_conv_created', table_name='message')
    op.drop_index('idx_message_created_at', table_name='message')
    op.drop_index('idx_message_conversation_id', table_name='message')
    op.drop_index('idx_conversation_user_id', table_name='conversation')

    # Drop tables (message first due to foreign key dependency)
    op.drop_table('message')
    op.drop_table('conversation')
