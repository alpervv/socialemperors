#!/bin/bash
S="$(cd "$(dirname "$0")" && pwd)"; export KUBECONFIG=$S/kindbin/kubeconfig PATH=$S/kindbin:$PATH; "$@"
