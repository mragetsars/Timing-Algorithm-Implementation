from abc import ABC, abstractmethod
from .dfg_creator import BaseNode, OperatorNode, IdentifierNode, OP_TYPES
from typing import List, Dict

class ScheduledNodeInfo:
    def __init__(self, node : OperatorNode, scheduled_time : int, resource_num : int):
        self.node = node
        self.scheduled_time = scheduled_time
        self.resource_num = resource_num

class ListScheduler(ABC):
    def __init__(self, dfg_root : BaseNode, numof_reources : dict):
        self.root = dfg_root
        if numof_reources is None:
            self.numof_resources = {op: 1 for op in OP_TYPES}
        else:
            self.numof_resources = numof_reources

        self.scheduled_nodes_info : List[ScheduledNodeInfo] = []
        
        # Helper to track all nodes in the graph
        self.all_nodes = []
        self._collect_nodes(self.root)

    def _collect_nodes(self, node):
        if node not in self.all_nodes:
            self.all_nodes.append(node)
            for op in node.operands:
                if op:
                    self._collect_nodes(op)

    def record_scheduled_node(self, node : OperatorNode, scheduled_time : int, resource_num : int):
        recorded_info = ScheduledNodeInfo(node=node, scheduled_time=scheduled_time, resource_num=resource_num)
        self.scheduled_nodes_info.append(recorded_info)

    def get_scheduling_info(self) -> List[ScheduledNodeInfo]:
        return sorted(self.scheduled_nodes_info, key = lambda node_info: node_info.node.id)

    @abstractmethod
    def find_candidate_nodes(self) -> List[OperatorNode]:
        pass

    @abstractmethod
    def select_from_frontier(self, frontier : dict) -> List[OperatorNode]:
        pass

    @abstractmethod
    def schedule(self) -> None:
        pass
    
    def is_executable(self, node: OperatorNode, current_schedule_ids: List[int]) -> bool:
        """Checks if all operands of a node are available (scheduled or identifiers)."""
        for operand in node.operands:
            if isinstance(operand, OperatorNode):
                if operand.id not in current_schedule_ids:
                    return False
        return True

class MinLatencyScheduler(ListScheduler):
    def __init__(self, dfg_root : BaseNode, numof_resources : dict):
        super().__init__(dfg_root=dfg_root, numof_reources=numof_resources)

    def find_candidate_nodes(self, scheduled_ids: List[int]) -> List[OperatorNode]:
        candidates = []
        for node in self.all_nodes:
            if isinstance(node, OperatorNode) and node.id not in scheduled_ids:
                if self.is_executable(node, scheduled_ids):
                    candidates.append(node)
        return candidates

    def select_from_frontier(self, frontier : List[OperatorNode]) -> Dict[str, List[OperatorNode]]:
        # Sort by ID to ensure deterministic behavior
        frontier.sort(key=lambda x: x.id)
        selected = {"ALU": [], "MUL": [], "LOG": []}
        
        # Group by type
        available_ops = {"ALU": [], "MUL": [], "LOG": []}
        for node in frontier:
            available_ops[node.op_type].append(node)
            
        # Select based on resource limits
        for op_type in OP_TYPES:
            count = self.numof_resources.get(op_type, 1)
            selected[op_type] = available_ops[op_type][:count]
            
        return selected

    def schedule(self) -> None:
        scheduled_ids = []
        time = 1
        
        # Count total operators to know when to stop
        total_ops = sum(1 for n in self.all_nodes if isinstance(n, OperatorNode))
        
        while len(scheduled_ids) < total_ops:
            candidates = self.find_candidate_nodes(scheduled_ids)
            if not candidates:
                break # Should not happen in a valid DAG
                
            selected_dict = self.select_from_frontier(candidates)
            
            # Record scheduled nodes
            resource_counters = {"ALU": 1, "MUL": 1, "LOG": 1}
            nodes_scheduled_this_cycle = []
            
            for op_type in OP_TYPES:
                for node in selected_dict[op_type]:
                    self.record_scheduled_node(node, time, resource_counters[op_type])
                    resource_counters[op_type] += 1
                    nodes_scheduled_this_cycle.append(node.id)
            
            if not nodes_scheduled_this_cycle:
                raise ValueError("No available unit can run the remaining operations")
            scheduled_ids.extend(nodes_scheduled_this_cycle)
            time += 1

class MinResourceScheduler(ListScheduler):
    def __init__(self, dfg_root : BaseNode, numof_resources : dict, max_time : int):
        super().__init__(dfg_root=dfg_root, numof_reources=numof_resources)
        self.max_time = max_time
        self.consumers = self._build_consumer_map()
        self.latest_time = self.find_latest_times()
        if any(t < 1 for t in self.latest_time.values()):
            raise ValueError("MaxTime is shorter than the expression's critical path")

    def _build_consumer_map(self):
        consumers = {node.id: [] for node in self.all_nodes}
        for node in self.all_nodes:
            if isinstance(node, OperatorNode):
                for op in node.operands:
                    if op:
                        consumers[op.id].append(node)
        return consumers

    def find_latest_times(self) -> dict:
        """Calculates ALAP (As Late As Possible) time for each node."""
        latest_time = {}
        
        # Initialize all identifiers with max_time + 1 (conceptually) or handle implicitly
        # We perform a recursive search with memoization
        
        def get_alap(node):
            if node.id in latest_time:
                return latest_time[node.id]
            
            node_consumers = self.consumers[node.id]
            
            if not node_consumers:
                # If it's a sink node (like the root), it must finish by max_time
                # Assuming result is needed at max_time, so op happens at max_time
                val = self.max_time
            else:
                # min(ALAP(successor)) - 1
                min_successor_start = float('inf')
                for consumer in node_consumers:
                    min_successor_start = min(min_successor_start, get_alap(consumer))
                val = min_successor_start - 1
            
            latest_time[node.id] = val
            return val

        for node in self.all_nodes:
            if isinstance(node, OperatorNode):
                get_alap(node)
                
        return latest_time
   
    def find_candidate_nodes(self, scheduled_ids: List[int]) -> List[OperatorNode]:
        candidates = []
        for node in self.all_nodes:
            if isinstance(node, OperatorNode) and node.id not in scheduled_ids:
                if self.is_executable(node, scheduled_ids):
                    candidates.append(node)
        return candidates

    def select_from_frontier(self, frontier : List[OperatorNode], current_time: int) -> Dict[str, List[OperatorNode]]:
        # Priority Function: Slack = ALAP - Current_Time
        # Lower slack means higher priority.
        
        frontier.sort(key=lambda x: (self.latest_time.get(x.id, self.max_time) - current_time, x.id))
        
        selected = {"ALU": [], "MUL": [], "LOG": []}
        available_ops = {"ALU": [], "MUL": [], "LOG": []}
        
        for node in frontier:
            available_ops[node.op_type].append(node)
            
        for op_type in OP_TYPES:
            # Resources are a starting allocation in latency-constrained mode.
            # Grow the pool when several ready operations reach zero slack.
            ready = available_ops[op_type]
            due = sum(self.latest_time[node.id] <= current_time for node in ready)
            capacity = max(self.numof_resources.get(op_type, 0), due)
            selected[op_type] = ready[:capacity]
            
        return selected

    def schedule(self) -> None:
        scheduled_ids = []
        time = 1
        total_ops = sum(1 for n in self.all_nodes if isinstance(n, OperatorNode))
        
        while len(scheduled_ids) < total_ops and time <= self.max_time:
            candidates = self.find_candidate_nodes(scheduled_ids)
            
            selected_dict = self.select_from_frontier(candidates, time)
            
            resource_counters = {"ALU": 1, "MUL": 1, "LOG": 1}
            nodes_scheduled_this_cycle = []
            
            for op_type in OP_TYPES:
                for node in selected_dict[op_type]:
                    self.record_scheduled_node(node, time, resource_counters[op_type])
                    resource_counters[op_type] += 1
                    nodes_scheduled_this_cycle.append(node.id)
            
            scheduled_ids.extend(nodes_scheduled_this_cycle)
            time += 1

        if len(scheduled_ids) != total_ops:
            raise ValueError("MaxTime elapsed with unscheduled operations")
