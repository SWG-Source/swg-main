#!/usr/bin/env bash
# Java 11+. Exercise the real quest search and ring math with deterministic engine responses.
set -eu
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "${1:-$root/dsrc}/sku.0/sys.server/compiled/game/script/library"
work=$(mktemp -d)
trap 'rm -f "$work/Spawn.java"; rmdir "$work"' EXIT
cat > "$work/Spawn.java" <<'JAVA'
class Spawn {
    static class obj_id { static final obj_id NULL_ID = new obj_id(); }
    static class location {
        float x, y, z;
        String area = "kashyyyk_main";
        obj_id cell;
        location() {}
        location(location l) { x=l.x; y=l.y; z=l.z; cell=l.cell; }
        public Object clone() { return new location(this); }
    }
    static obj_id player = new obj_id();
    static location origin = new location();
    static int checks, reject, warnings;
    static String warning;
    static boolean floor, sameFloor = true, interior = true, building;
    static location getLocation(obj_id p) { return origin; }
    static boolean isOnAFloor(obj_id p) { return floor; }
    static boolean getCollidesWithObject(location l,float r) { return ++checks <= reject; }
    static obj_id[] getNonCreaturesInRange(location l,float r) {
        return building ? new obj_id[]{player} : new obj_id[0];
    }
    static String getTemplateName(obj_id o) { return "object/building/test.iff"; }
    static boolean isRelativePointOnSameFloorAsObject(obj_id p,float x,float z) { return sameFloor; }
    static boolean isValidInteriorLocation(location l) { return interior; }
    static float getFloorHeightAtRelativePointOnSameFloorAsObject(obj_id p,float x,float z) { return 8; }
    static float getHeightAtLocation(float x,float z) { return 18; }
    static void WARNING(String text) { warning=text; warnings++; }
    static void debugServerConsoleMsg(obj_id p,String msg) {}
    static float rand() { return .5f; }
    static int rand(int a,int b) { return b==360 ? (checks==0 ? 90 : 270) : 1; }
    static float rand(float a,float b) { return (a+b)/2; }
    static float getDistance(location a,location b) { return (float)Math.hypot(a.x-b.x,a.z-b.z); }
    static class utils {
JAVA
sed -n '/public static location getRandomLocationInRing(/,/^    }/p; /public static location rotatePointXZ(/,/^    }/p' utils.java >> "$work/Spawn.java"
echo '    }' >> "$work/Spawn.java"
sed -n '/public static location getRandom2DLocationAroundLocation(/,/public static location getRandom2DLocationInRing(/{ /public static location getRandom2DLocationInRing(/!p; }' groundquests.java >> "$work/Spawn.java"
cat >> "$work/Spawn.java" <<'JAVA'
    static location search(float x,float z,float min,float max,int blocked) throws Exception {
        checks=warnings=0;
        warning="";
        reject=blocked;
        return getRandom2DLocationAroundLocation(player,x,z,min,max);
    }
    public static void main(String[] args) throws Exception {
        origin.x=236; origin.z=-395;
        location l=search(0,0,5,15,0);
        assert checks==1 && l.x==246 && l.y==18 && warnings==0;
        l=search(0,0,5,15,1);
        assert checks==2 && getDistance(origin,l)==10 : "retry radius "+getDistance(origin,l);
        l=search(8,-13,8,15,1);
        assert l.x==232.5f && l.z==-408 && warnings==0;
        l=search(8,-13,0,0,0);
        assert l.x==244 && l.z==-408;
        search(8,-13,0,0,1);
        assert checks==1 && warnings==1 && warning.contains("lastRejection=collision");
        search(0,0,15,25,99);
        assert checks==100 && warnings==0;
        l=search(0,0,15,25,100);
        assert checks==100 && warnings==1 && getDistance(origin,l)<=3;
        building=true;
        search(0,0,5,15,0);
        assert warning.contains("lastRejection=building");
        building=false; floor=true; sameFloor=false;
        search(0,0,5,15,0);
        assert warning.contains("lastRejection=floor");
        sameFloor=true; origin.cell=player; interior=false;
        search(0,0,5,15,0);
        assert warning.contains("lastRejection=interior");
        interior=true;
        l=search(0,0,5,15,0);
        assert warnings==0 && l.y==8 && l.cell==player && origin.x==236 && origin.z==-395;
        System.out.println("11 ground quest spawn cases passed");
    }
}
JAVA
java -ea "$work/Spawn.java"
