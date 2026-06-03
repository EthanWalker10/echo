import asyncio
import sys
from src.core.paths import init_dirs
from src.services.interview_service import InterviewService

async def main():
    # Initialize necessary directories
    init_dirs()
    
    # Start the interview service
    service = InterviewService()
    await service.start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
