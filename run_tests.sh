#!/bin/bash
# Test runner script for Unix/Linux/macOS

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default values
ACTION="all"
TYPE="all"
VERBOSE=""
COVERAGE=""

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        test|install|style|run|all)
            ACTION="$1"
            shift
            ;;
        --type)
            TYPE="$2"
            shift 2
            ;;
        -v|--verbose)
            VERBOSE="--verbose"
            shift
            ;;
        --coverage)
            COVERAGE="--coverage"
            shift
            ;;
        -h|--help)
            echo "Usage: $0 [ACTION] [OPTIONS]"
            echo "Actions: test, install, style, run, all"
            echo "Options:"
            echo "  --type TYPE     Type of tests (all, unit, api, integration, performance, edge_cases, fast)"
            echo "  -v, --verbose   Verbose output"
            echo "  --coverage      Generate coverage report"
            echo "  -h, --help      Show this help"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

echo -e "${GREEN}🧪 Azhar E-Commerce Demo App Test Runner${NC}"
echo -e "${BLUE}📁 Working directory: $(pwd)${NC}"

# Build Python command
PYTHON_CMD="python3 run_tests.py $ACTION"

if [[ "$TYPE" != "all" ]]; then
    PYTHON_CMD="$PYTHON_CMD --type $TYPE"
fi

if [[ -n "$VERBOSE" ]]; then
    PYTHON_CMD="$PYTHON_CMD $VERBOSE"
fi

if [[ -n "$COVERAGE" ]]; then
    PYTHON_CMD="$PYTHON_CMD $COVERAGE"
fi

# Execute the command
echo -e "${YELLOW}Executing: $PYTHON_CMD${NC}"
eval $PYTHON_CMD

echo -e "${GREEN}✅ Test runner completed successfully!${NC}"