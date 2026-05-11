const btn = document.getElementById('uploadButton');
const loadOrigin = document.getElementById('loadOrigin')
const fileInput = document.getElementById('fileInput');
const downloadLink = document.getElementById('downloadLink');
const originImage = document.getElementById('originImage');
const colorsNumber = document.getElementById("colorsNumber");
const schemaImage = document.getElementById('schemaImage');

const defaultImageSrc = '/static/default.png';

colorsNumber.min = 1;
colorsNumber.max = 16;
colorsNumber.step = 1;
colorsNumber.value = 16;

loadOrigin.addEventListener('click', () => {
    fileInput.click();
});

fileInput.addEventListener('change', function(event) {
    const file = event.target.files[0];

    if (file) {
        const fileName = file.name;
        const fileExtension = fileName.split('.').pop().toLowerCase();
        
        if (fileExtension !== 'png' || file.type !== 'image/png') {
            alert("Файл должен быть формата PNG");
            fileInput.value = '';
            return;
        }

        const reader = new FileReader();
        reader.onload = function(event) {
            originImage.src = event.target.result;
            originImage.style.display = 'block';
            downloadLink.classList.add('disabled');
            btn.classList.remove('disabled');
            schemaImage.src = defaultImageSrc;
        };

        reader.readAsDataURL(file);
    }
});

btn.addEventListener('click', async () => {
    if (fileInput.files.length === 0){
        alert("Выберите png файл")
        return;
    }
    
    downloadLink.classList.add('disabled');

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);
    formData.append("colors", colorsNumber.value);
    try{
        const responce = await fetch ('http://' + window.API_BASE_URL + '/create_schema', {
            method: 'POST',
            body: formData,
        });

        if (!responce.ok) {
            alert("Ошибка!")
            return;
        }

        const blob = await responce.blob();
        const url = window.URL.createObjectURL(blob);

        let filename = 'default_name.png';

        const contentDisposition = responce.headers.get('Content-Disposition');
        
        if (contentDisposition){
            const fileNameMatch = contentDisposition.match(/filename="?([^"; ]+)"?/i);
            console.log(fileNameMatch[1]);
            if (fileNameMatch.length > 1) {
                filename = fileNameMatch[1];
                console.log(filename);
            }
        }

        downloadLink.href = url;
        downloadLink.download = filename;
        downloadLink.classList.remove('disabled');
        schemaImage.src = url;
        
    } catch (error) {
        console.error('Ошибка:', error);
    }
});