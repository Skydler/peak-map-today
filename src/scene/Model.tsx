import { useLoader } from "@react-three/fiber";
import { useMemo } from "react";
import { Mesh } from "three";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { materials, type Layer } from "./materials";

/** A generated model. Its node names say which material each layer needs. */
export default function Model({ url }: { url: string }) {
  const { scene } = useLoader(GLTFLoader, url, (loader) => {
    loader.setMeshoptDecoder(MeshoptDecoder);
  });
  const layers = useMemo(() => {
    const found: Mesh[] = [];
    scene.updateMatrixWorld(true);
    scene.traverse((node) => {
      if (node instanceof Mesh) found.push(node);
    });
    return found;
  }, [scene]);

  return layers.map((mesh) => (
    <mesh
      key={mesh.name}
      geometry={mesh.geometry}
      material={materials[mesh.name as Layer] ?? materials.solid}
      position={mesh.position}
      scale={mesh.scale}
      castShadow={mesh.name !== "water" && mesh.name !== "lava"}
      receiveShadow
    />
  ));
}
