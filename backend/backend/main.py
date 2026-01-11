from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from collections import defaultdict, deque
from fastapi.middleware.cors import CORSMiddleware

# --------------------------------------------------
# App initialization
# --------------------------------------------------

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.get("/")
def read_root():
    return {"Ping": "Pong"}


# --------------------------------------------------
# Request models
# --------------------------------------------------

class Node(BaseModel):
    id: str


class Edge(BaseModel):
    source: str
    target: str


class Pipeline(BaseModel):
    nodes: List[Node]
    edges: List[Edge]


# --------------------------------------------------
# DAG validation using Kahn's Algorithm
# --------------------------------------------------

def is_dag(nodes: List[Node], edges: List[Edge]) -> bool:
    # Build adjacency list
    graph = defaultdict(list)

    # Initialize indegree count for each node
    indegree = {node.id: 0 for node in nodes}

    # Populate graph and indegree
    for edge in edges:
        graph[edge.source].append(edge.target)
        indegree[edge.target] += 1

    # Queue for nodes with zero indegree
    queue = deque([node_id for node_id, deg in indegree.items() if deg == 0])

    visited = 0

    # Process nodes
    while queue:
        current = queue.popleft()
        visited += 1

        for neighbor in graph[current]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                queue.append(neighbor)

    # If all nodes are visited, graph is a DAG
    return visited == len(nodes)


# --------------------------------------------------
# Main API endpoint
# --------------------------------------------------

@app.post("/pipelines/parse")
def parse_pipeline(pipeline: Pipeline):
    num_nodes = len(pipeline.nodes)
    num_edges = len(pipeline.edges)
    dag = is_dag(pipeline.nodes, pipeline.edges)

    return {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "is_dag": dag
    }
