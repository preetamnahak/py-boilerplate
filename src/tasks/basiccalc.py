import time
from tasks.interface import ITask
import structlog
from dto_tasks.basiccalc import BasicCalcParams, BasicCalcResult


class BasicCalc(ITask[BasicCalcParams, BasicCalcResult]):
    log = structlog.get_logger()
    
    # Define payload and result models as class variables
    payload_model = BasicCalcParams
    result_model = BasicCalcResult

    def __init__(self):
        self.log.info("task init complete")

    def _run(self, params: BasicCalcParams) -> BasicCalcResult:
        self.log.info("Processing payload", params=params.model_dump())
        
        nums = params.nums
        opr = params.opr

        # Simulate CPU heavy computation - BEGIN
        if opr == '+':
            result_value = sum(nums)
        elif opr == '*':
            result_value = 1
            for num in nums:
                result_value *= num
        else:
            raise ValueError(f"Invalid operation: {opr}. Use '+' or '*'")

        time.sleep(3) 
        # Simulate CPU heavy computation - END

        if opr == '+':
            result = BasicCalcResult(sum=result_value, status="completed")
        else:
            result = BasicCalcResult(product=result_value, status="completed")
            
        self.log.info("Computation complete", result=result)
        return result