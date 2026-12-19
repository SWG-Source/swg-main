#!/usr/bin/env bash
# From a built Linux server checkout, with Bash and JDK 11+.
set -eu
cd "$(dirname "$0")/../.."
game=sku.0/sys.server/compiled/game
src=dsrc/$game
work=$(mktemp -d)
trap 'rm -f "$work/ExitTest.java"; rmdir "$work"' EXIT
failed=0
javap -s -private "data/$game/script/base_class.class" |
    grep -A1 'native void _sendDirtyCellPermissionsUpdateToClient(long, long, boolean);' |
    grep -Fq 'descriptor: (JJZ)V'
if ! strings build/bin/SwgGameServer | grep -Fxq _sendDirtyCellPermissionsUpdateToClient; then
    echo "Missing native cell permission update" >&2
    failed=1
fi

# Use the real exit method and compare its queued callbacks with the spawn table.
cat > "$work/ExitTest.java" <<'JAVA'
import java.util.*;
import java.nio.file.*;
class ExitTest {
    static class obj_id {}
    static class dictionary extends HashMap<String,obj_id> {}
    final obj_id player=new obj_id(), cave=new obj_id(), hall=new obj_id();
    final Map<String,obj_id> rooms=new HashMap<>();
    final Map<obj_id,dictionary> pending=new HashMap<>();
    final Set<obj_id> allowed=new HashSet<>();
    obj_id getSelf(){return cave;}
    obj_id getTopMostContainer(obj_id o){return cave;}
    String getFirstName(obj_id p){return "Test";}
    obj_id getCellId(obj_id c,String name){assert c==cave; return name.equals("hall3") ? hall : rooms.get(name);}
    boolean isIdValid(obj_id o){return o!=null;}
    boolean permissionsIsAllowed(obj_id o,obj_id p){assert o!=null && p==player; return allowed.contains(o);}
    void messageTo(obj_id room,String method,dictionary params,int delay,boolean guaranteed){
        assert method.equals("removeFromList") && delay==3 && !guaranteed;
        assert pending.put(room,params)==null;
    }
JAVA
sed -n '/public void reLockDoor(/,/^    }/p' "$src/script/theme_park/dungeon/geonosian_madbio_bunker/leaving.java" >> "$work/ExitTest.java"
cat >> "$work/ExitTest.java" <<'JAVA'
    void check() throws Exception {
        pending.clear();
        reLockDoor(player,player);
        assert pending.keySet().equals(allowed) : "wrong cells scheduled for relock";
        pending.forEach((room,d)->{
            assert d.get("room")==room && d.get("player")==player;
        });
    }
    void run(String path) throws Exception {
        for(String row: Files.readAllLines(Paths.get(path))){
            String[] fields=row.split("\\t",-1);
            if(fields.length>12 && fields[12].trim().endsWith(".door_lock"))
                rooms.put(fields[11],new obj_id());
        }
        assert rooms.containsKey("assistant_armory");
        check();
        allowed.add(rooms.get("assistant_armory"));
        check();
        allowed.addAll(rooms.values());
        check();
        allowed.remove(rooms.remove("lab1"));
        check();
        System.out.println("Geocave relock cases passed");
    }
    public static void main(String[] args) throws Exception {new ExitTest().run(args[0]);}
}
JAVA
java -ea "$work/ExitTest.java" "$src/datatables/spawning/dungeon/geonosian_bunker_spawner.tab"
exit "$failed"
