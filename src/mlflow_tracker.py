"""
MLFlow Integration for Agent Step Tracking
Provides experiment tracking and tracing for agentic workflows
"""
import mlflow
import time
from typing import Dict, Any

class AgentTracker:
    """Track agent steps and experiments with MLFlow"""
    
    def __init__(self, experiment_name: str = "MedMap_AI_Agent"):
        mlflow.set_experiment(experiment_name)
        self.run = None
    
    def start_run(self, run_name: str):
        """Start a new MLFlow run"""
        self.run = mlflow.start_run(run_name=run_name)
        return self.run
    
    def log_step(self, step_num: int, step_name: str, input_data: Any, output_data: Any, citations: int):
        """Log a single agent step"""
        if self.run:
            mlflow.log_param(f"step_{step_num}_name", step_name)
            mlflow.log_metric(f"step_{step_num}_citations", citations)
            mlflow.log_text(str(input_data), f"step_{step_num}_input.txt")
            mlflow.log_text(str(output_data), f"step_{step_num}_output.txt")
    
    def log_final_metrics(self, total_steps: int, total_citations: int, execution_time: float):
        """Log final run metrics"""
        if self.run:
            mlflow.log_metric("total_steps", total_steps)
            mlflow.log_metric("total_citations", total_citations)
            mlflow.log_metric("execution_time_seconds", execution_time)
    
    def end_run(self):
        """End the current MLFlow run"""
        if self.run:
            mlflow.end_run()
            self.run = None
