from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.core.database import get_postgres_session, get_neo4j_session
from app.models.user import User
from app.schemas.knowledge import KnowledgeNode, KnowledgeEdge, GraphData, GraphQueryRequest
from app.services.knowledge import KnowledgeService

router = APIRouter()


async def get_current_user(
    db: AsyncSession = Depends(get_postgres_session)
) -> User:
    # TODO: Implement JWT token verification
    # For now, return a dummy user
    return User(
        id="dummy-id",
        email="user@example.com",
        name="Test User",
        organization_id="dummy-org-id"
    )


@router.get("/nodes", response_model=List[KnowledgeNode])
async def get_nodes(
    node_type: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get knowledge nodes with optional filtering"""
    knowledge_service = KnowledgeService(db)
    nodes = await knowledge_service.get_nodes(
        organization_id=current_user.organization_id,
        node_type=node_type,
        limit=limit,
        offset=offset
    )
    return nodes


@router.get("/nodes/{node_id}", response_model=KnowledgeNode)
async def get_node(
    node_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get a specific knowledge node"""
    knowledge_service = KnowledgeService(db)
    node = await knowledge_service.get_node_by_id(node_id, current_user.organization_id)
    
    if not node:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Node not found"
        )
    
    return node


@router.get("/edges", response_model=List[KnowledgeEdge])
async def get_edges(
    edge_type: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get knowledge edges with optional filtering"""
    knowledge_service = KnowledgeService(db)
    edges = await knowledge_service.get_edges(
        organization_id=current_user.organization_id,
        edge_type=edge_type,
        limit=limit,
        offset=offset
    )
    return edges


@router.post("/graph", response_model=GraphData)
async def get_graph(
    query: GraphQueryRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get graph data based on query parameters"""
    knowledge_service = KnowledgeService(db)
    graph_data = await knowledge_service.get_graph_data(
        organization_id=current_user.organization_id,
        query=query
    )
    return graph_data


@router.get("/timeline/{entity_id}")
async def get_entity_timeline(
    entity_id: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Get timeline for a specific entity"""
    knowledge_service = KnowledgeService(db)
    timeline = await knowledge_service.get_entity_timeline(
        entity_id=entity_id,
        organization_id=current_user.organization_id,
        start_date=start_date,
        end_date=end_date
    )
    return timeline


@router.post("/search")
async def search_knowledge(
    query: str,
    filters: Optional[dict] = None,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
):
    """Search the knowledge graph"""
    knowledge_service = KnowledgeService(db)
    results = await knowledge_service.search_knowledge(
        query=query,
        organization_id=current_user.organization_id,
        filters=filters,
        limit=limit
    )
    return results
