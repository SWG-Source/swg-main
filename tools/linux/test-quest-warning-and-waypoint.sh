#!/usr/bin/env bash
# Run from a built server tree. No database or running server required.
set -eu
cd "$(dirname "$0")/../.."
game=sku.0/sys.server/compiled/game
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
failed=0

# Compare the Java declaration with the registration retained in the linked binary.
javap -private -s "data/$game/script/base_class.class" > "$work/base.txt"
grep -A1 'native void _triggerServerWarning(java.lang.String);' "$work/base.txt" |
    grep -Fq 'descriptor: (Ljava/lang/String;)V'
if ! strings build/bin/SwgGameServer | grep -Fxq _triggerServerWarning; then
    echo "Missing _triggerServerWarning in SwgGameServer" >&2
    failed=1
fi

# Compile the actual handler with deterministic engine responses.
player=dsrc/$game/script/player/base/base_player.java
cat > "$work/Warp.java" <<'JAVA'
class Warp {
    static class obj_id {}
    static class location { String area; float x, y, z; obj_id cell; }
    static final int SCRIPT_CONTINUE = 1;
    boolean admin;
    int lookups, warps, messages;
    location destination;
    boolean isGod(obj_id self) { return admin; }
    location getWaypointLocation(obj_id id) { lookups++; return destination; }
    String getWaypointName(obj_id id) { return "Test"; }
    void sendSystemMessageTestingOnly(obj_id self, String text) { messages++; }
    void warpPlayer(obj_id self, String area, float x, float y, float z, obj_id cell, Object... args) {
        assert area.equals("kashyyyk_main") && x == 240 && z == -390;
        warps++;
    }
JAVA
sed -n '/^    public int OnWaypointWarpRequested(/,/^    }/p' "$player" >> "$work/Warp.java"
cat >> "$work/Warp.java" <<'JAVA'
    void request() throws Exception {
        int result = OnWaypointWarpRequested(new obj_id(), new obj_id());
        assert result == SCRIPT_CONTINUE;
    }
    public static void main(String[] args) throws Exception {
        Warp test = new Warp();
        test.request();
        assert test.lookups == 0 && test.messages == 0 && test.warps == 0;
        test.admin = true;
        test.request();
        test.destination = new location();
        test.request();
        test.destination.area = "";
        test.request();
        assert test.messages == 3 && test.warps == 0;
        test.destination.area = "kashyyyk_main";
        test.destination.x = 240;
        test.destination.z = -390;
        test.request();
        assert test.warps == 1;
        System.out.println("Five waypoint cases passed");
    }
}
JAVA
java -ea "$work/Warp.java"
exit "$failed"
