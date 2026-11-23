import java.io.File;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
public final class ModelPackAudit {
    static Object field(Object o,String n)throws Exception{Field f=o.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(o);}
    static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
    public static void main(String[] args)throws Exception{
        Path root=Path.of(args[0]).toRealPath();Set<String> expected=Set.of(Arrays.copyOfRange(args,1,args.length));
        Class<?> parser=Class.forName("viewpoint.packs.PackManifest");Method parse=parser.getDeclaredMethod("parse",List.class);parse.setAccessible(true);
        Object pack=parse.invoke(null,Files.readAllLines(root.resolve("package.properties")));
        check(((List<?>)field(pack,"errors")).isEmpty(),"manifest errors");Map<?,?> models=(Map<?,?>)field(pack,"models"),binds=(Map<?,?>)field(pack,"binds");check(models.keySet().equals(expected)&&binds.keySet().equals(expected),"coverage");
        for(String sprite:expected){Method target=binds.get(sprite).getClass().getDeclaredMethod("model");target.setAccessible(true);check(sprite.equals(target.invoke(binds.get(sprite))),"binding target: "+sprite);}
        Method load=Class.forName("viewpoint.packs.PackLoads").getDeclaredMethod("load",File.class,Path.class);load.setAccessible(true);int total=0;
        for(var entry:models.entrySet()){
            Object data=load.invoke(null,root.resolve(entry.getValue().toString()).toFile(),root);float[] v=(float[])field(data,"vertices");int[] ix=(int[])field(data,"indices");
            check(ix.length>0&&ix.length<=1500,"mesh budget: "+entry.getKey());
            boolean ground=false;for(int i=0;i<v.length;i+=9)ground|=v[i+1]==0;check(ground,"floor contact: "+entry.getKey());
            for(int i=0;i<v.length;i+=9){for(int j=0;j<8;j++)check(Float.isFinite(v[i+j]),"nonfinite");check(Math.abs(v[i])<=0.5&&Math.abs(v[i+2])<=0.5&&v[i+1]>=0&&v[i+1]<=1,"bounds");check(v[i+6]>=0&&v[i+6]<=1&&v[i+7]>=0&&v[i+7]<=1,"UV");}
            for(int i=0;i<ix.length;i+=3){int a=ix[i]*9,b=ix[i+1]*9,c=ix[i+2]*9;float x=v[b]-v[a],y=v[b+1]-v[a+1],z=v[b+2]-v[a+2],xx=v[c]-v[a],yy=v[c+1]-v[a+1],zz=v[c+2]-v[a+2];check((y*zz-z*yy)*v[a+3]+(z*xx-x*zz)*v[a+4]+(x*yy-y*xx)*v[a+5]>0,"winding: "+entry.getKey());}
            check((int)field(data,"width")<=128&&(int)field(data,"height")<=64,"texture budget");check(((byte[][])field(data,"levels")).length==4,"mips");total+=ix.length/3;
        }
        System.out.println("Native Viewpoint loader passed: "+expected.size()+" models/bindings, "+total+" triangles.");
    }
}
