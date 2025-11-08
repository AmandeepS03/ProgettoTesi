using UnityEngine;

public class CameraPositionManager : MonoBehaviour
{
    // Posizioni e rotazioni predefinite
    private Vector3 mainCameraPosition = new Vector3(1.973f, 1.751f, 2.912f);
    private Vector3 mainCameraRotation = new Vector3(0f, -448.583f, 0f);

    private Vector3 cameraWAPosition = new Vector3(-5.33f, 1.63f, 4.19f);
    private Vector3 cameraWARotation = new Vector3(0f, -37.162f, 0f);

    // Metodo per impostare la vista "MainCamera"
    public void SetToMainCameraView(Transform cameraOffset)
    {
        if (cameraOffset == null)
        {
            Debug.LogWarning("Camera Offset non assegnato!");
            return;
        }

        cameraOffset.position = mainCameraPosition;
        cameraOffset.rotation = Quaternion.Euler(mainCameraRotation);
    }

    // Metodo per impostare la vista "CameraWA"
    public void SetToCameraWAView(Transform cameraOffset)
    {
        if (cameraOffset == null)
        {
            Debug.LogWarning("Camera Offset non assegnato!");
            return;
        }

        cameraOffset.position = cameraWAPosition;
        cameraOffset.rotation = Quaternion.Euler(cameraWARotation);
    }
}
