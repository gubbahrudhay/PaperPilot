"""Knowledge Graph router for version 1 REST API."""

import logging
from fastapi import APIRouter, HTTPException

from app.memory.manager import memory_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/knowledge", tags=["v1 Knowledge Graph"])


@router.get("/graph")
async def get_knowledge_graph():
    """Retrieve full nodes and edges data structure for force-directed D3.js visualization."""
    try:
        from cognee.infrastructure.databases.graph.get_graph_engine import get_graph_engine
        graph_client = await get_graph_engine()
        nodes, edges = await graph_client.get_graph_data()
        
        formatted_nodes = []
        for node_id, node_data in nodes:
            # Clean up properties
            props = dict(node_data)
            # Ensure type or label
            props["id"] = str(node_id)
            props["label"] = props.get("name", str(node_id))
            formatted_nodes.append(props)

        formatted_edges = []
        for edge_id, edge_data in edges:
            # Clean up edge data
            props = dict(edge_data)
            formatted_edges.append({
                "id": str(edge_id),
                "source": str(props.get("source")),
                "target": str(props.get("target")),
                "relationship": props.get("relationship_name", "connected_to")
            })

        return {
            "nodes": formatted_nodes,
            "edges": formatted_edges
        }
    except Exception as e:
        logger.error(f"Error fetching knowledge graph: {e}", exc_info=True)
        # Fallback empty graph
        return {"nodes": [], "edges": []}


@router.get("/node/{node_id}")
async def get_node_details(node_id: str):
    """Retrieve a single node's detailed connections, confidence, and context logs."""
    try:
        from cognee.infrastructure.databases.graph.get_graph_engine import get_graph_engine
        graph_client = await get_graph_engine()
        nodes, edges = await graph_client.get_graph_data()
        
        target_node = None
        for n_id, n_data in nodes:
            if str(n_id) == node_id:
                target_node = dict(n_data)
                target_node["id"] = str(n_id)
                break
                
        if not target_node:
             raise HTTPException(status_code=404, detail=f"Node {node_id} not found.")

        # Find adjacent edges
        connections = []
        for e_id, e_data in edges:
            props = dict(e_data)
            src = str(props.get("source"))
            tgt = str(props.get("target"))
            if src == node_id:
                connections.append({"to": tgt, "relationship": props.get("relationship_name", "connected_to")})
            elif tgt == node_id:
                connections.append({"from": src, "relationship": props.get("relationship_name", "connected_to")})

        target_node["connections"] = connections
        return target_node
    except Exception as e:
        logger.error(f"Error fetching node details: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/expand")
async def expand_graph():
    """Manually trigger the LLM consolidation loop to prune duplicate concepts and rebuild relationships."""
    try:
        result = await memory_manager.reflect_memory()
        return result
    except Exception as e:
        logger.error(f"Error triggering graph expansion: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
