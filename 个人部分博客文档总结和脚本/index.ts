// // const enum Hejie {
// //   up = 1,
// //   down,
// //   left,
// //   right,
// // }
// // enum Type {
// //   a = "A",
// //   b = "B",
// // }

// // const enum Direction {
// //   Up = 1,
// //   Down,
// //   Left,
// //   Right,
// // }
// // type test = `${Hejie}-Haha`;

// // type PickFuncProp<T> = {
// //   [P in keyof T]: T[P] extends Function ? P : never;
// // }[keyof T];

// // interface tt {
// //   fn: function;
// //   name: string;
// //   age: number;
// // }
// // type jin = PickFuncProp<tt>;
function limitLoad(urls, handler, limit) {
    const sequence = [].concat(urls);
    let promises = [];
    promises = sequence.splice(0, limit).map((url, index) => {
        return handler(url).then(() => {
            return index;
        });
    });
    let p = Promise.race(promises);
    // <!-- sequence经过splice后会剔除掉已经请求的数据 -->
    // <!-- 然后下面的操作是把promise串起来串成一个promise串 -->
    for (let i = 0; i < sequence.length; i++) {
        p = p.then((res) => {
            promises[res] = handler(sequence[i]).then(() => {
                return res;
            });
            return Promise.race(promises);
        });
    }
}

/**
 * @param {*} urls 图片url数组
 * @param {*} handler 处理函数
 * @param {*} limit 同时执行的最大个数
 */
function limitLoad(urls, handler, limit) {}
function loadImg(url) {
    return new Promise((resolve, reject) => {
        let time = Math.random() * 1000;
        setTimeout(() => {
            console.warn(`${url}加载完成`);
            resolve(`${url}加载完成`);
        }, time);
    });
}

let dataList = new Array(19).fill(0).map((d, i) => i);
limitLoad(dataList, loadImg, 3);

// const arr = [1, 2, 3, 4, 5];

// // 从索引2开始删除1个元素
// const deleted = arr.splice(1, 1);
// console.log(arr); // [1, 2, 4, 5]
// console.log(deleted); // [3]

// // 从索引1开始删除2个元素
// arr.splice(1, 2);
// console.log(arr);

// 最终面试题

// 模拟异步任务 - 图片下载
function downloadImage(url, delay = 1000) {
    return new Promise((resolve, reject) => {
        setTimeout(() => {
            // 模拟 20% 的失败率
            if (Math.random() < 0.2) {
                reject(new Error(`Failed to download ${url}`));
            } else {
                resolve(`Downloaded: ${url}`);
            }
        }, delay);
    });
}

// 请实现这个类
class TaskScheduler {
    constructor(concurrency = 3) {
        // TODO: 实现构造函数
    }

    // 添加任务到队列
    addTask(taskFn) {
        // TODO: 实现添加任务逻辑
    }

    // 开始执行所有任务
    async execute() {
        // TODO: 实现任务执行逻辑
    }
}

// 使用示例
const scheduler = new TaskScheduler(3); // 最多同时执行3个任务

// 添加任务
const urls = ["image1.jpg", "image2.jpg", "image3.jpg", "image4.jpg", "image5.jpg", "image6.jpg"];

urls.forEach((url) => {
    scheduler.addTask(() => downloadImage(url));
});

// 执行所有任务
scheduler.execute().then((results) => {
    console.log("所有任务完成:", results);
});

// 答案
// class TaskScheduler {
//     constructor(concurrency = 3) {
//         this.concurrency = concurrency; // 最大并发数
//         this.tasks = []; // 任务队列
//         this.running = 0; // 当前运行任务数
//         this.results = []; // 结果数组
//         this.index = 0; // 当前任务索引
//     }

//     addTask(taskFn) {
//         this.tasks.push(taskFn);
//     }

//     async execute() {
//         return new Promise((resolve, reject) => {
//             if (this.tasks.length === 0) {
//                 resolve([]);
//                 return;
//             }

//             this.results = new Array(this.tasks.length);
//             this.completed = 0;
//             this.onComplete = resolve;
//             this.onError = reject;

//             // 启动初始任务
//             this.startTasks();
//         });
//     }

//     startTasks() {
//         while (this.running < this.concurrency && this.index < this.tasks.length) {
//             this.runTask(this.index++);
//         }
//     }

//     async runTask(taskIndex) {
//         this.running++;

//         try {
//             const result = await this.tasks[taskIndex]();
//             this.results[taskIndex] = { status: "fulfilled", value: result };
//         } catch (error) {
//             this.results[taskIndex] = { status: "rejected", reason: error };
//         }

//         this.running--;
//         this.completed++;

//         // 检查是否所有任务完成
//         if (this.completed === this.tasks.length) {
//             this.onComplete(this.results);
//         } else {
//             // 启动下一个任务
//             this.startTasks();
//         }
//     }
// }
