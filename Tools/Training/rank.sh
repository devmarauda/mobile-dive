#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
swiftc -parse-as-library iOS/App/{LaunchName,Channel,TypingLayout,FlightPolicy,OwnerWords,PhoneSetting,Direct,PhoneMove,RouterSetup,RouterModels,MindStep,MindList,ScreenRead,CallStage}.swift Sources/AliasGhost/Ghost.swift Tools/Training/Rank.swift -o "$work/rank"
"$work/rank" "$@"
